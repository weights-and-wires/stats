/**
 * Counts a student's active time on a chapter, and the parts of it they've
 * seen, for their teacher. The backend's `tracking` module has the rules and
 * caps what each beat can add.
 *
 * A second counts when the tab is visible and the student scrolled, typed,
 * pointed, or touched in the last minute. It goes to the problem being
 * worked on, the card holding the focus or else the card across the middle
 * of the screen, found by its `data-problem`; otherwise it goes to reading.
 * A part of the page counts as seen after five active seconds on screen: an
 * element with `data-track`, such as the opening, or a `section` with
 * `data-section` and its id. What was counted goes to the server every 15
 * seconds, and at once when the tab hides, the page closes, or the reader
 * leaves the chapter or changes level.
 *
 * Nothing is counted for a teacher, or for a teacher viewing as a student.
 */

import { useEffect } from "react";

import { studyApi, type ProblemRef, type Tier } from "./api";
import { useAuth } from "./auth";

const IDLE_MS = 60_000;
const BEAT_MS = 15_000;
const SEEN_SECONDS = 5;
const INPUTS = ["scroll", "keydown", "pointerdown", "pointermove", "wheel", "touchstart"] as const;

function today(): string {
  const now = new Date();
  const pad = (n: number) => String(n).padStart(2, "0");
  return `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`;
}

/** How much of an element is on screen is enough to call it seen: half of it, or 40% of the screen. */
function onScreen(node: Element, height: number): boolean {
  const box = node.getBoundingClientRect();
  const visible = Math.min(box.bottom, height) - Math.max(box.top, 0);
  return visible > 0 && visible >= Math.min(box.height * 0.5, height * 0.4);
}

/** The problem being worked on: the card with the focus, or the one across the middle of the screen. */
function currentProblem(height: number): ProblemRef | null {
  const focused = document.activeElement?.closest<HTMLElement>("[data-problem]");
  if (focused?.dataset.problem) return focused.dataset.problem;
  const middle = height / 2;
  for (const card of document.querySelectorAll<HTMLElement>("[data-problem]")) {
    const box = card.getBoundingClientRect();
    if (box.top <= middle && box.bottom >= middle) return card.dataset.problem ?? null;
  }
  return null;
}

export function useStudyTracker(slug: string | null | undefined, tier: Tier | null | undefined) {
  const { user } = useAuth();
  const on = !!slug && !!tier && !!user && user.role !== "teacher" && !user.impersonator;

  useEffect(() => {
    if (!on || !slug || !tier) return;
    let lastInput = Date.now();
    let reading = 0;
    let problems: Record<ProblemRef, number> = {};
    let fresh: string[] = [];
    const dwell = new Map<string, number>();
    const seen = new Set<string>();

    const input = () => {
      lastInput = Date.now();
    };
    const active = () => document.visibilityState === "visible" && Date.now() - lastInput < IDLE_MS;

    function tick() {
      if (!active()) return;
      const height = window.innerHeight;
      const problem = currentProblem(height);
      if (problem) problems[problem] = (problems[problem] ?? 0) + 1;
      else reading += 1;
      for (const node of document.querySelectorAll<HTMLElement>("[data-track], section[data-section][id]")) {
        const id = node.dataset.track ?? node.id;
        if (!id || seen.has(id) || !onScreen(node, height)) continue;
        const after = (dwell.get(id) ?? 0) + 1;
        dwell.set(id, after);
        if (after >= SEEN_SECONDS) {
          seen.add(id);
          fresh.push(id);
        }
      }
    }

    function flush() {
      if (reading === 0 && Object.keys(problems).length === 0 && fresh.length === 0) return;
      const beat = { tier: tier!, day: today(), reading, problems, seen: fresh };
      reading = 0;
      problems = {};
      fresh = [];
      // A lost beat is a few seconds lost, not worth a retry.
      studyApi.beat(slug!, beat).catch(() => undefined);
    }

    const onVisibility = () => {
      if (document.visibilityState === "hidden") flush();
      else input();
    };
    for (const name of INPUTS) window.addEventListener(name, input, { capture: true, passive: true });
    document.addEventListener("visibilitychange", onVisibility);
    window.addEventListener("pagehide", flush);
    const ticking = window.setInterval(tick, 1000);
    const beating = window.setInterval(flush, BEAT_MS);
    return () => {
      flush();
      for (const name of INPUTS) window.removeEventListener(name, input, { capture: true });
      document.removeEventListener("visibilitychange", onVisibility);
      window.removeEventListener("pagehide", flush);
      window.clearInterval(ticking);
      window.clearInterval(beating);
    };
  }, [on, slug, tier]);
}
