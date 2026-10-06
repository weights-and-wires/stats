/**
 * The running order of a lesson in Present mode, built from the lesson, its
 * deck, and its chapter. Present mode and its notes window both build it, so
 * the two always agree on what item 5 is.
 *
 * The order is: a title card; the deck's slides with each chosen section
 * placed before the first slide that teaches it, by its `book_section` (a
 * section no slide names follows the section before it); then the problems;
 * then the teacher's own slides that go at the end. Slides that teach a
 * section the lesson leaves out are dropped, and so is an authored deck's own
 * title slide, because the title card already opens the lesson.
 */

import type { Chapter, Deck, Problem, ProblemRef, Slide, SlideSet, TeachLesson } from "../../../lib/api";
import { pickSections, resolveRef } from "../../../lib/lessons";
import { chosenPractice, chosenProblems, chosenSections, tierParts } from "../../../components/teach/editor/draft";

export type PresentItem =
  | { kind: "title"; key: string; title: string }
  | { kind: "slide"; key: string; title: string; slide: Slide }
  | { kind: "section"; key: string; title: string; id: string; deep: boolean; body: string; number: string }
  | { kind: "problem"; key: string; title: string; ref: ProblemRef; problem: Problem; label: string };

const KIND_WORD: Record<string, string> = { classwork: "Classwork", homework: "Homework", practice: "Practice" };

/** A section's text without its own `##` heading, which the stage shows as the title. */
function sectionBody(markdown: string): string {
  const lines = markdown.split("\n");
  const at = lines.findIndex((line) => /^## /.test(line));
  return (at >= 0 ? lines.slice(at + 1) : lines).join("\n").trim();
}

/**
 * Where each section card goes among the slides: the index of the slide it
 * comes before, in the order `sections` lists them.
 *
 * A card goes before the first slide that teaches its section. A card for
 * a section no slide teaches goes before the next section's card, so it
 * follows the section before it, or after the last slide when no later
 * section has a slide. `bookSections` holds each slide's `book_section`.
 */
export function sectionAnchors(bookSections: (string | null | undefined)[], sections: string[]): number[] {
  const first = new Map<string, number>();
  bookSections.forEach((id, i) => {
    if (id && !first.has(id)) first.set(id, i);
  });
  const out = sections.map((id) => first.get(id) ?? -1);
  let next = bookSections.length;
  for (let i = out.length - 1; i >= 0; i -= 1) {
    if (out[i] < 0) out[i] = next;
    else next = out[i];
  }
  return out;
}

export function presentItems(lesson: TeachLesson, deck: Deck, chapter: Chapter): PresentItem[] {
  const tier = deck.tier;
  const body = chapter.tiers[tier];
  const parts = tierParts(chapter, tier);
  const selection = {
    sections: lesson.tier === tier ? lesson.sections : null,
    problems: lesson.tier === tier ? lesson.problems : null,
    practice: lesson.tier === tier ? lesson.practice : null,
    hidden_slides: lesson.hidden_slides,
  };

  // The teacher's slides placed "at the end" go after the problems. A
  // lecture slide that teaches a section the teacher left out goes too.
  const trailing = new Set(lesson.extra_slides.filter((slide) => !slide.after).map((slide) => slide.id));
  const chosen = new Set(chosenSections(selection, parts));
  const known = new Set([...parts.core, ...parts.deep].map((section) => section.id));
  const slides = deck.slides.filter(
    (slide) =>
      slide.kind !== "title" &&
      !trailing.has(slide.id) &&
      !(slide.book_section && known.has(slide.book_section) && !chosen.has(slide.book_section)),
  );

  const sections = [...parts.core, ...parts.deep].filter((section) => chosen.has(section.id));
  const cards: PresentItem[] = sections.map((section) => {
    const source = section.deep ? (body?.deep?.body ?? "") : (body?.body ?? "");
    const coreIndex = parts.core.findIndex((s) => s.id === section.id);
    const deepIndex = parts.deep.findIndex((s) => s.id === section.id);
    return {
      kind: "section",
      key: section.id,
      title: section.title,
      id: section.id,
      deep: !!section.deep,
      body: sectionBody(pickSections(source, [section.id], !!section.deep)),
      number: section.deep ? `Going deeper ${deepIndex + 1}` : `§${coreIndex + 1}`,
    };
  });
  const order = sectionAnchors(
    slides.map((slide) => slide.book_section),
    sections.map((section) => section.id),
  );

  const out: PresentItem[] = [];
  for (let at = 0; at <= slides.length; at += 1) {
    order.forEach((anchor, i) => {
      if (anchor === at) out.push(cards[i]);
    });
    const slide = slides[at];
    if (slide) out.push({ kind: "slide", key: slide.id, title: slide.title || "Untitled slide", slide });
  }

  const practice = chosenPractice(selection, parts).slice(0, lesson.practice_visible);
  for (const ref of [...chosenProblems(selection, parts), ...practice]) {
    const found = resolveRef(chapter, ref);
    if (!found) continue;
    out.push({
      kind: "problem",
      key: ref,
      title: found.problem.title || `${KIND_WORD[found.kind]} ${found.index + 1}`,
      ref,
      problem: found.problem,
      label: `${KIND_WORD[found.kind]} ${found.index + 1}`,
    });
  }

  for (const slide of deck.slides) {
    if (trailing.has(slide.id)) out.push({ kind: "slide", key: slide.id, title: slide.title || "Untitled slide", slide });
  }

  return [{ kind: "title", key: "title", title: lesson.title }, ...out];
}

/** What the notes show for an item: the narration, a slide's speaker notes, or a problem's answer and working. */
export function itemNotes(item: PresentItem | undefined): { label: string; text: string }[] {
  if (!item) return [];
  if (item.kind === "slide") return item.slide.notes.trim() ? [{ label: item.slide.kind === "lecture" ? "Narration" : "Speaker notes", text: item.slide.notes }] : [];
  if (item.kind === "problem") {
    const out: { label: string; text: string }[] = [];
    if (item.problem.hint) out.push({ label: "Hint", text: item.problem.hint });
    if (item.problem.correct.length) out.push({ label: "Correct choice", text: item.problem.correct.join(", ") });
    if (item.problem.answer) out.push({ label: "Answer", text: item.problem.answer });
    if (item.problem.solution) out.push({ label: "Working", text: item.problem.solution });
    return out;
  }
  return [];
}

export const KIND_LABEL: Record<PresentItem["kind"], string> = {
  title: "Title",
  slide: "Slide",
  section: "Section",
  problem: "Problem",
};

/** The channel the stage and its notes window talk over. */
export function channelName(lessonId: string | number): string {
  return `stats-present-${lessonId}`;
}

export type TimerState = { running: boolean; elapsed: number; since: number | null };

export function timerMs(timer: TimerState, now: number): number {
  return timer.elapsed + (timer.running && timer.since !== null ? now - timer.since : 0);
}

export function clockText(ms: number): string {
  const total = Math.max(0, Math.floor(ms / 1000));
  const h = Math.floor(total / 3600);
  const m = Math.floor((total % 3600) / 60);
  const s = total % 60;
  const pad = (n: number) => String(n).padStart(2, "0");
  return h > 0 ? `${h}:${pad(m)}:${pad(s)}` : `${m}:${pad(s)}`;
}

/**
 * Where to stand in `next` after the running order changes from `prev`, as
 * on a switch to the other set of slides: the item at `index`, or the
 * nearest one before it, that `next` also has, matched by key. Sections,
 * problems, the title card, and the teacher's own slides are in both sets'
 * orders; the tier's slides are not.
 */
export function followItem(prev: PresentItem[], next: PresentItem[], index: number): number {
  for (let k = Math.min(index, prev.length - 1); k >= 0; k -= 1) {
    const at = next.findIndex((item) => item.key === prev[k].key);
    if (at >= 0) return at;
  }
  return 0;
}

/** Messages between the stage and the notes window. */
export type PresentMessage =
  | { type: "state"; index: number; timer: TimerState; reveal: number; set?: SlideSet }
  | { type: "go"; index: number }
  | { type: "step"; by: 1 | -1 }
  | { type: "timer"; action: "toggle" | "reset" }
  | { type: "hello" };
