/**
 * Sharing a lesson or a class. A teacher's main job on these pages is to get
 * a link to a student, so the link is always shown in full, one tap copies
 * it, and on a phone a second tap hands it to the system share sheet.
 */

import { useEffect, useRef, useState } from "react";

import type { Audience, MemberRef } from "../../lib/api";
import { ConfirmButton, ErrorLine } from "./kit";

/** The link that enrolls a student in a class, built from the class's join code. */
export function classJoinUrl(code: string): string {
  return `${window.location.origin}/join/${code}`;
}

/** Whether this browser has a share sheet, such as on a phone. */
export function canShare(): boolean {
  return typeof navigator !== "undefined" && typeof navigator.share === "function";
}

/**
 * Copies text, falling back to a hidden field where the clipboard API is off,
 * such as a page served over plain HTTP on a local network.
 */
export async function copyText(value: string): Promise<boolean> {
  try {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(value);
      return true;
    }
  } catch {
    // Fall through to the older route.
  }
  try {
    const field = document.createElement("textarea");
    field.value = value;
    field.setAttribute("readonly", "");
    field.style.position = "fixed";
    field.style.opacity = "0";
    document.body.appendChild(field);
    field.select();
    const ok = document.execCommand("copy");
    document.body.removeChild(field);
    return ok;
  } catch {
    return false;
  }
}

/** A copy button whose look the caller chooses, which says "Copied" for a moment. */
export function CopyAction({
  value,
  label = "Copy link",
  className = "btn btn-secondary",
}: {
  value: string;
  label?: string;
  className?: string;
}) {
  const [state, setState] = useState<"idle" | "copied" | "failed">("idle");
  const timer = useRef<number | undefined>(undefined);
  useEffect(() => () => window.clearTimeout(timer.current), []);
  return (
    <button
      type="button"
      className={className}
      onClick={async () => {
        const ok = await copyText(value);
        setState(ok ? "copied" : "failed");
        window.clearTimeout(timer.current);
        timer.current = window.setTimeout(() => setState("idle"), 1600);
      }}
    >
      <span aria-live="polite">{state === "copied" ? "Copied" : state === "failed" ? "Couldn't copy" : label}</span>
    </button>
  );
}

/** Opens the system share sheet. Renders nothing where there isn't one, because Copy covers it. */
export function ShareAction({
  url,
  title,
  text,
  className = "btn btn-secondary",
}: {
  url: string;
  title: string;
  text?: string;
  className?: string;
}) {
  if (!canShare()) return null;
  return (
    <button
      type="button"
      className={className}
      onClick={() => {
        navigator.share({ url, title, text }).catch(() => undefined);
      }}
    >
      Share
    </button>
  );
}

/**
 * The share panel: the link in full, the short code for reading aloud, and
 * the buttons. `onRotate` adds a "New link" button that retires the old one.
 */
export function ShareCard({
  url,
  code,
  title,
  big = false,
  onRotate,
  rotating = false,
  error,
  hint = "Students open the link, sign in or create an account, and the lesson appears on their dashboard.",
}: {
  url: string;
  code: string;
  title: string;
  big?: boolean;
  onRotate?: () => void;
  rotating?: boolean;
  error?: unknown;
  hint?: string;
}) {
  return (
    <div className={`rounded-xl border border-rule bg-raise ${big ? "p-5 sm:p-6" : "p-4"}`}>
      <p className="text-[12.5px] font-medium text-ink-3">Share link</p>
      <input
        readOnly
        value={url}
        aria-label="Share link"
        onFocus={(event) => event.currentTarget.select()}
        className={`field mt-1 font-mono ${big ? "text-[16px]! sm:text-[17px]!" : "py-1.5! text-[14px]!"}`}
      />
      <div className="mt-3 flex flex-wrap items-center gap-2">
        <CopyAction value={url} className={big ? "btn btn-primary" : "btn btn-secondary"} />
        <ShareAction url={url} title={title} text={`Join "${title}"`} />
        <span className="flex-1" />
        <span className="text-[12.5px] text-ink-3">
          Code{" "}
          <span className={`font-mono font-semibold tracking-[0.14em] text-ink ${big ? "text-[1.2rem]" : "text-[14px]"}`}>
            {code}
          </span>
        </span>
        {onRotate && (
          <ConfirmButton
            label="New link"
            confirm="Replace it? The old link stops working."
            onConfirm={onRotate}
            busy={rotating}
            className="btn btn-ghost"
          />
        )}
      </div>
      {hint && <p className="mt-2 text-[12.5px] leading-snug text-ink-3">{hint}</p>}
      {error ? (
        <div className="mt-2">
          <ErrorLine error={error} />
        </div>
      ) : null}
    </div>
  );
}

/** Up to `max` names, then "and N more". */
export function namesList(members: MemberRef[], max = 2): string {
  const names = members.map((member) => member.name || member.username);
  if (names.length <= max) {
    return names.length === 2 ? `${names[0]} and ${names[1]}` : names.join(", ");
  }
  return `${names.slice(0, max).join(", ")}, and ${names.length - max} more`;
}

/** Who a lesson is for, in a few words. */
export function audienceText(lesson: { audience: Audience; class_name: string | null; members: MemberRef[] }): string {
  if (lesson.audience === "class" && lesson.class_name) {
    return lesson.members.length > 0
      ? `${lesson.class_name}, plus ${lesson.members.length} more`
      : `Everyone in ${lesson.class_name}`;
  }
  if (lesson.members.length === 0) return "Anyone with the link";
  return namesList(lesson.members);
}
