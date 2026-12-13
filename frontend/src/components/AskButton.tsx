import { useEffect, useState } from "react";

type AssistantState = { open: boolean; live: boolean };

declare global {
  interface Window {
    /** The voice tutor's widget, loaded from /assistant/widget.js. */
    assistant?: { toggle(): void; readonly isOpen: boolean; readonly isLive: boolean };
  }
}

/**
 * Opens the voice tutor's panel. The widget (weights-and-wires/assistant) is a
 * separate script loaded by index.html, so the button appears only once that
 * script is ready, and follows its state through the "assistant:state" event.
 */
export default function AskButton() {
  const [state, setState] = useState<AssistantState | null>(() =>
    window.assistant ? { open: window.assistant.isOpen, live: window.assistant.isLive } : null,
  );

  useEffect(() => {
    const onReady = () =>
      window.assistant && setState({ open: window.assistant.isOpen, live: window.assistant.isLive });
    const onState = (event: Event) => setState((event as CustomEvent<AssistantState>).detail);
    window.addEventListener("assistant:ready", onReady);
    window.addEventListener("assistant:state", onState);
    onReady();
    return () => {
      window.removeEventListener("assistant:ready", onReady);
      window.removeEventListener("assistant:state", onState);
    };
  }, []);

  if (!state) return null;
  return (
    <button
      type="button"
      onClick={() => window.assistant?.toggle()}
      aria-pressed={state.open}
      aria-label={state.live ? "Voice tutor: call in progress" : "Ask the voice tutor about this page"}
      title="Ask the tutor (Alt+Shift+A)"
      className="relative flex min-h-10 items-center gap-1.5 rounded-md px-2 text-[13px] font-medium text-ink-3 transition-colors hover:bg-[color-mix(in_oklab,var(--ink)_6%,transparent)] hover:text-ink aria-pressed:text-accent lg:min-h-8 lg:px-2.5 lg:shadow-[inset_0_0_0_1px_var(--rule-strong)]"
    >
      <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden>
        <path d="M12 3a3 3 0 0 0-3 3v6a3 3 0 0 0 6 0V6a3 3 0 0 0-3-3Zm-7 9a7 7 0 0 0 14 0m-7 7v2" />
      </svg>
      <span className="hidden lg:inline">Ask</span>
      {state.live && <span className="absolute right-1 top-1 h-[7px] w-[7px] animate-pulse rounded-full bg-accent motion-reduce:animate-none lg:static" aria-hidden />}
    </button>
  );
}
