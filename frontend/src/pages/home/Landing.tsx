import { Link } from "react-router-dom";

import Mark from "../../components/Mark";
import { minutes } from "../../components/LecturePlayer";
import { TIER_LABEL, TierDot } from "../../components/TierSwitch";
import type { LectureSummary } from "../../lib/api";
import { useAuth } from "../../lib/auth";

/**
 * The only page a visitor who isn't signed in sees. The book is private: a
 * student reads what their teacher opens for them, so this page shows none
 * of it, no contents and no lectures, only the two ways in.
 */
export default function Landing() {
  const { registration, available } = useAuth();
  const canRegister = available && registration !== "off";

  return (
    <div className="min-h-0 flex-1 overflow-y-auto overscroll-contain">
      <section className="flex min-h-full items-center bg-[radial-gradient(ellipse_at_top_right,color-mix(in_oklab,var(--accent)_9%,transparent),transparent_60%)]">
        <div className="mx-auto w-full max-w-[34rem] px-4 py-14 sm:px-8">
          <p className="flex items-center gap-2 text-[12.5px] font-semibold uppercase tracking-[0.14em] text-ink-3">
            <Mark size={16} />
            A statistics course
          </p>
          <h1 className="mt-4 font-serif text-[2.4rem] font-semibold leading-[1.08] tracking-[-0.02em] text-ink text-balance sm:text-[3rem]">
            Statistics, four times over
          </h1>
          <p className="mt-5 font-serif text-[1.1rem] leading-relaxed text-ink-2">
            This book is open to the students of one teacher. Sign in to read the chapters your teacher has opened for
            you.
          </p>
          {canRegister && (
            <p className="mt-3 text-[14.5px] leading-relaxed text-ink-3">
              New here? Create an account, and your teacher approves it before you can start reading.
            </p>
          )}
          <div className="mt-7 flex flex-wrap gap-2.5">
            <Link to="/signin?next=%2F" className="btn btn-primary min-h-11! px-5! text-[14.5px]!">
              Sign in
              <span aria-hidden>→</span>
            </Link>
            {canRegister && (
              <Link to="/register" className="btn btn-secondary min-h-11! px-5! text-[14.5px]!">
                Create an account
              </Link>
            )}
          </div>
        </div>
      </section>
    </div>
  );
}

/** A lecture as a poster card, which opens it in the book, playing. */
export function LectureTile({
  lecture,
  note,
}: {
  lecture: LectureSummary & { chapter_title: string; chapter_index?: number };
  note?: string;
}) {
  return (
    <Link
      to={`/book/${lecture.slug}?tier=${lecture.tier}#lecture`}
      className="group block overflow-hidden rounded-xl border border-rule bg-raise transition-[border-color,box-shadow] hover:border-rule-strong hover:shadow-[var(--shadow)]"
    >
      <span className="relative block aspect-video bg-black">
        {lecture.poster && (
          <img src={lecture.poster} alt="" loading="lazy" className="h-full w-full object-cover opacity-90 transition-opacity group-hover:opacity-100" />
        )}
        <span className="absolute inset-0 flex items-center justify-center">
          <span className="flex size-10 items-center justify-center rounded-full bg-white/90 text-black shadow-md transition-transform group-hover:scale-105">
            <svg width="15" height="15" viewBox="0 0 14 14" aria-hidden>
              <path d="M4 2.5v9l7.5-4.5z" fill="currentColor" />
            </svg>
          </span>
        </span>
        <span className="absolute bottom-2 right-2 rounded bg-black/70 px-1.5 py-0.5 text-[11.5px] font-medium tabular-nums text-white">
          {minutes(lecture.duration)}
        </span>
      </span>
      <span className="block p-3.5">
        <span className="flex items-center gap-1.5 text-[12px] text-ink-3">
          <TierDot tier={lecture.tier} />
          {TIER_LABEL[lecture.tier]}
          {lecture.chapter_index ? ` · Chapter ${lecture.chapter_index}` : ""} · {lecture.sections} sections
        </span>
        <span className="mt-1 block text-[14.5px] font-medium leading-snug text-ink group-hover:text-accent">
          {lecture.chapter_title}
        </span>
        {note && <span className="mt-0.5 block truncate text-[12.5px] text-ink-3">{note}</span>}
      </span>
    </Link>
  );
}
