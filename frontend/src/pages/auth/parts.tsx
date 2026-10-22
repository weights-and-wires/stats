import type { ReactNode } from "react";

import type { JoinResult } from "../../lib/api";

/** The scrolling pane and narrow column for an account-related page. */
export function AuthPage({ children }: { children: ReactNode }) {
  return (
    <div className="min-h-0 flex-1 overflow-y-auto overscroll-contain">
      <div className="mx-auto w-full max-w-[26rem] px-4 pb-16 pt-8 sm:pt-14">{children}</div>
    </div>
  );
}

/** A raised card for account information. */
export function AuthCard({ children, className = "" }: { children: ReactNode; className?: string }) {
  return <div className={`rounded-xl border border-rule bg-raise p-5 sm:p-6 ${className}`}>{children}</div>;
}


/** Normalises a class or lesson code the way the server does: no spaces or dashes, upper case. */
export function cleanCode(value: string): string {
  return value.toUpperCase().replace(/[\s-]/g, "");
}

/** Where a join goes next and what to say when it gets there. */
export function afterJoin(joined: JoinResult | null, fallback = "/"): { to: string; notice: string | null } {
  if (!joined) return { to: fallback, notice: null };
  if (joined.kind === "lesson" && joined.lesson && !joined.pending) {
    return { to: `/learn/lessons/${joined.lesson.id}`, notice: `You've joined the lesson ${joined.lesson.title}.` };
  }
  if (joined.kind === "lesson") {
    return {
      to: "/",
      notice: "You've joined the lesson. It appears in your lessons once your teacher publishes it.",
    };
  }
  return { to: "/", notice: joined.class ? `You've joined the class ${joined.class.name}.` : "You've joined the class." };
}
