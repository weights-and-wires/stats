/**
 * The switch between a tier's two sets of slides, for a teacher: the student
 * slides, which are the lecture's frames, and the teacher slides, which are
 * the authored deck with speaker notes. Nobody else sees it, because nobody
 * else can have the teacher slides.
 *
 * `useSlideSet` remembers the choice for the browser tab's session, per
 * place it is used, so a teacher who switches once keeps that set while
 * paging around.
 */

import { useCallback, useEffect, useState } from "react";

import { SLIDE_SET_LABEL, teachApi, type SlideSet } from "../lib/api";

const SETS: SlideSet[] = ["student", "teacher"];

export default function SlideSetSwitch({
  value,
  onChange,
  counts,
}: {
  value: SlideSet;
  onChange: (set: SlideSet) => void;
  /** How many slides each set has, shown beside its name when given. */
  counts?: Partial<Record<SlideSet, number>>;
}) {
  return (
    <div
      role="radiogroup"
      aria-label="Which slides"
      className="inline-flex max-w-full shrink-0 gap-0.5 rounded-lg bg-chrome p-[3px] shadow-[inset_0_0_0_1px_var(--rule)]"
    >
      {SETS.map((set) => {
        const active = set === value;
        const count = counts?.[set];
        return (
          <button
            key={set}
            type="button"
            role="radio"
            aria-checked={active}
            onClick={() => onChange(set)}
            className={`flex min-h-7 items-center gap-1.5 rounded-md px-2.5 text-[12.5px] font-medium whitespace-nowrap transition-colors ${
              active ? "bg-raise text-ink shadow-[inset_0_0_0_1px_var(--rule-strong)]" : "text-ink-3 hover:text-ink"
            }`}
          >
            {SLIDE_SET_LABEL[set]}
            {count !== undefined && <span className="tabular-nums text-ink-4">{count}</span>}
          </button>
        );
      })}
    </div>
  );
}

function readSet(key: string, fallback: SlideSet): SlideSet {
  try {
    const stored = window.sessionStorage.getItem(`stats-slide-set:${key}`);
    return stored === "student" || stored === "teacher" ? stored : fallback;
  } catch {
    return fallback;
  }
}

/**
 * A slide set chosen with `SlideSetSwitch`, kept for the tab's session under
 * `key`. Pass `enabled: false` for anyone who isn't a teacher: they always
 * get the student set, whatever was stored.
 */
export function useSlideSet(
  key: string,
  fallback: SlideSet,
  enabled: boolean,
  /** A set a link asked for, such as `?set=teacher`, which wins over the stored one. */
  asked?: string | null,
): [SlideSet, (set: SlideSet) => void] {
  const [chosen, setChosen] = useState<SlideSet>(() =>
    asked === "student" || asked === "teacher" ? asked : readSet(key, fallback),
  );
  const choose = useCallback(
    (set: SlideSet) => {
      setChosen(set);
      try {
        window.sessionStorage.setItem(`stats-slide-set:${key}`, set);
      } catch {
        // Private browsing can refuse storage. The choice still holds on this page.
      }
    },
    [key],
  );
  return [enabled ? chosen : "student", choose];
}

/**
 * How many teacher slides each chapter and level has, keyed `slug|tier`, for
 * a teacher. For anyone else it stays empty and asks the server nothing.
 */
export function useTeacherSlideCounts(enabled: boolean): Map<string, number> {
  const [counts, setCounts] = useState<Map<string, number>>(() => new Map());
  useEffect(() => {
    if (!enabled) {
      setCounts(new Map());
      return;
    }
    let live = true;
    teachApi
      .slideCounts()
      .then((body) => {
        if (live) setCounts(new Map(body.slides.map((entry) => [`${entry.slug}|${entry.tier}`, entry.count])));
      })
      .catch(() => undefined);
    return () => {
      live = false;
    };
  }, [enabled]);
  return counts;
}
