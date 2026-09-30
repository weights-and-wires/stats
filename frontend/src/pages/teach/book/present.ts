/**
 * The running order of a lesson in Present mode, built from the lesson, its
 * deck, and its chapter. Present mode and its notes window both build it, so
 * the two always agree on what item 5 is.
 *
 * The order is: a title card; the deck's slides with each chosen section
 * placed after the last lecture slide that teaches it (a section no slide
 * names follows the section before it); then the problems; then the
 * teacher's own slides that go at the end.
 */

import type { Chapter, Deck, Problem, ProblemRef, Slide, TeachLesson } from "../../../lib/api";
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

  // The teacher's slides placed "at the end" go after the problems.
  const trailing = new Set(lesson.extra_slides.filter((slide) => !slide.after).map((slide) => slide.id));
  const out: PresentItem[] = deck.slides
    .filter((slide) => !trailing.has(slide.id))
    .map((slide) => ({ kind: "slide", key: slide.id, title: slide.title || "Untitled slide", slide }));

  const chosen = new Set(chosenSections(selection, parts));
  const sections = [...parts.core, ...parts.deep].filter((section) => chosen.has(section.id));
  let previous = -1;
  sections.forEach((section) => {
    const source = section.deep ? (body?.deep?.body ?? "") : (body?.body ?? "");
    const coreIndex = parts.core.findIndex((s) => s.id === section.id);
    const deepIndex = parts.deep.findIndex((s) => s.id === section.id);
    const item: PresentItem = {
      kind: "section",
      key: section.id,
      title: section.title,
      id: section.id,
      deep: !!section.deep,
      body: sectionBody(pickSections(source, [section.id], !!section.deep)),
      number: section.deep ? `Going deeper ${deepIndex + 1}` : `§${coreIndex + 1}`,
    };
    let at = -1;
    out.forEach((entry, i) => {
      if (entry.kind === "slide" && entry.slide.book_section === section.id) at = i;
    });
    if (at >= 0) {
      // After the slide and any of the teacher's slides that follow it.
      while (out[at + 1]?.kind === "slide" && (out[at + 1] as { slide: Slide }).slide.kind === "custom") at += 1;
    } else if (previous >= 0) {
      at = previous;
    } else {
      // Before the first slide that teaches a later section, or at the end.
      const later = out.findIndex((entry) => entry.kind === "slide" && !!entry.slide.book_section);
      at = later >= 0 ? later - 1 : out.length - 1;
    }
    out.splice(at + 1, 0, item);
    previous = at + 1;
  });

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

/** What the notes show for an item: the narration, a slide's notes, or a problem's answer and working. */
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

/** Messages between the stage and the notes window. */
export type PresentMessage =
  | { type: "state"; index: number; timer: TimerState; reveal: number }
  | { type: "go"; index: number }
  | { type: "step"; by: 1 | -1 }
  | { type: "timer"; action: "toggle" | "reset" }
  | { type: "hello" };
