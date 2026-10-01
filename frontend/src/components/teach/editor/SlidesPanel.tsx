/**
 * A lesson's deck: the lecture's slides, each of which the teacher can hide,
 * and slides of the teacher's own, in Markdown with mathematics, placed after
 * any lecture slide.
 */

import { useDeferredValue, useMemo, useState } from "react";

import Markdown from "../../Markdown";
import type { Chapter, ExtraSlide, Slide, Tier } from "../../../lib/api";
import { deckOrder } from "../../../lib/lessons";
import { ConfirmButton, Field, plural } from "../kit";
import { SlideThumb } from "./Outline";
import type { Draft } from "./draft";

/** A tier's lecture sections as slides, the way the server builds them. */
export function lectureSlides(chapter: Chapter, tier: Tier): Slide[] {
  return (chapter.lectures[tier]?.sections ?? []).map((section) => ({
    id: `lecture:${section.id}`,
    kind: "lecture",
    title: section.title,
    body: "",
    notes: section.notes,
    image: section.image,
    start: section.start,
    end: section.end,
    book_section: section.book_section,
  }));
}

export default function SlidesPanel({
  chapter,
  draft,
  onChange,
}: {
  chapter: Chapter;
  draft: Draft;
  onChange: (patch: Partial<Draft>) => void;
}) {
  const lectureDeck = useMemo(() => lectureSlides(chapter, draft.tier), [chapter, draft.tier]);
  const [editing, setEditing] = useState<ExtraSlide | "new" | null>(null);
  const order = deckOrder(lectureDeck, draft.hidden_slides, draft.extra_slides);
  const shown = order.filter((entry) => entry.kind === "custom" || !entry.hidden).length;
  let number = 0;

  function toggleHidden(id: string) {
    onChange({
      hidden_slides: draft.hidden_slides.includes(id) ? draft.hidden_slides.filter((entry) => entry !== id) : [...draft.hidden_slides, id],
    });
  }

  function saveCustom(slide: ExtraSlide) {
    const exists = draft.extra_slides.some((entry) => entry.id === slide.id);
    onChange({
      extra_slides: exists ? draft.extra_slides.map((entry) => (entry.id === slide.id ? slide : entry)) : [...draft.extra_slides, slide],
    });
    setEditing(null);
  }

  return (
    <div>
      <div className="flex flex-wrap items-center gap-2">
        <p className="min-w-0 flex-1 text-[13px] leading-snug text-ink-3">
          {plural(shown, "slide")} in the deck
          {draft.hidden_slides.length > 0 && `, ${draft.hidden_slides.length} hidden`}.{" "}
          {lectureDeck.length > 0
            ? "Hide the lecture slides you don't need and add your own."
            : "This level's lecture isn't ready yet, so the deck holds only the slides you add."}
        </p>
        <button type="button" className="btn btn-secondary" onClick={() => setEditing("new")} disabled={editing !== null}>
          Add slide
        </button>
      </div>

      {editing === "new" && (
        <div className="mt-3">
          <CustomSlideForm lectureDeck={lectureDeck} onSave={saveCustom} onCancel={() => setEditing(null)} />
        </div>
      )}

      <ol className="mt-3 border-t border-rule">
        {order.map((entry) => {
          if (entry.kind === "lecture") {
            const { slide, hidden } = entry;
            if (!hidden) number += 1;
            return (
              <li key={slide.id} className={`flex items-center gap-2.5 border-b border-rule py-2 ${hidden ? "opacity-55" : ""}`}>
                <span className="w-5 shrink-0 text-right text-[12px] tabular-nums text-ink-4">{hidden ? "" : number}</span>
                <span className="w-16 shrink-0 overflow-hidden rounded">
                  <SlideThumb src={slide.image} title={slide.title} />
                </span>
                <span className={`min-w-0 flex-1 text-[13px] leading-snug ${hidden ? "text-ink-3 line-through" : "text-ink-2"}`}>
                  <Markdown variant="inline">{slide.title}</Markdown>
                </span>
                <button
                  type="button"
                  aria-pressed={hidden}
                  aria-label={`${hidden ? "Show" : "Hide"} slide: ${slide.title}`}
                  onClick={() => toggleHidden(slide.id)}
                  className="btn btn-ghost min-h-8! w-14 px-2!"
                >
                  {hidden ? "Show" : "Hide"}
                </button>
              </li>
            );
          }
          const { slide } = entry;
          number += 1;
          if (editing !== "new" && editing?.id === slide.id) {
            return (
              <li key={slide.id} className="border-b border-rule py-3">
                <CustomSlideForm lectureDeck={lectureDeck} initial={slide} onSave={saveCustom} onCancel={() => setEditing(null)} />
              </li>
            );
          }
          return (
            <li key={slide.id} className="flex items-center gap-2.5 border-b border-rule bg-chrome py-2 pr-1">
              <span className="w-5 shrink-0 text-right text-[12px] tabular-nums text-ink-4">{number}</span>
              <span className="min-w-0 flex-1 text-[13px] font-medium leading-snug text-ink">
                <Markdown variant="inline">{slide.title || "Untitled slide"}</Markdown>
              </span>
              <span className="shrink-0 rounded-full px-1.5 text-[11px] font-medium text-accent shadow-[inset_0_0_0_1px_color-mix(in_oklab,var(--accent)_35%,transparent)]">
                Yours
              </span>
              <button
                type="button"
                className="btn btn-ghost min-h-8! px-2!"
                onClick={() => setEditing(slide)}
                disabled={editing !== null}
                aria-label={`Edit slide: ${slide.title}`}
              >
                Edit
              </button>
              <ConfirmButton
                label="Delete"
                confirm="Delete?"
                className="btn btn-ghost min-h-8! px-2!"
                onConfirm={() => onChange({ extra_slides: draft.extra_slides.filter((entry) => entry.id !== slide.id) })}
              />
            </li>
          );
        })}
      </ol>
    </div>
  );
}

function CustomSlideForm({
  lectureDeck,
  initial,
  onSave,
  onCancel,
}: {
  lectureDeck: Slide[];
  initial?: ExtraSlide;
  onSave: (slide: ExtraSlide) => void;
  onCancel: () => void;
}) {
  const [title, setTitle] = useState(initial?.title ?? "");
  const [body, setBody] = useState(initial?.body ?? "");
  const [notes, setNotes] = useState(initial?.notes ?? "");
  const [after, setAfter] = useState<string>(initial?.after ?? lectureDeck[lectureDeck.length - 1]?.id ?? "");
  // The preview runs the full Markdown pipeline, KaTeX included, so it
  // trails the typing rather than holding each keystroke up.
  const preview = useDeferredValue(body);
  const key = initial?.id ?? "new";

  return (
    <div className="rounded-xl border border-rule-strong bg-raise p-3.5">
      <p className="text-[13.5px] font-semibold text-ink">{initial ? "Edit slide" : "New slide"}</p>
      <div className="mt-3 space-y-3">
        <Field label="Title" htmlFor={`slide-title-${key}`}>
          <input
            id={`slide-title-${key}`}
            autoFocus
            value={title}
            maxLength={200}
            onChange={(event) => setTitle(event.target.value)}
            className="field py-1.5!"
          />
        </Field>
        <Field label="Body" htmlFor={`slide-body-${key}`} hint="Markdown, with $…$ and $$…$$ for mathematics.">
          <textarea
            id={`slide-body-${key}`}
            rows={6}
            value={body}
            maxLength={20000}
            onChange={(event) => setBody(event.target.value)}
            className="field resize-y font-mono text-[13px]!"
          />
        </Field>
        <div>
          <p className="text-[12.5px] font-medium text-ink-3">Preview</p>
          <div className="slide-stage mt-1">
            <div className="slide-frame">
              <h2 className="slide-title">{title ? <Markdown variant="inline">{title}</Markdown> : <span className="text-ink-4">Untitled slide</span>}</h2>
              <div className="slide-body">{preview.trim() ? <Markdown>{preview}</Markdown> : null}</div>
            </div>
          </div>
        </div>
        <Field label="Speaker notes" htmlFor={`slide-notes-${key}`}>
          <textarea
            id={`slide-notes-${key}`}
            rows={2}
            value={notes}
            maxLength={20000}
            onChange={(event) => setNotes(event.target.value)}
            className="field resize-y"
          />
        </Field>
        <Field label="Position" htmlFor={`slide-after-${key}`}>
          <select id={`slide-after-${key}`} value={after} onChange={(event) => setAfter(event.target.value)} className="field py-1.5!">
            {lectureDeck.map((slide, index) => (
              <option key={slide.id} value={slide.id}>
                After {index + 1}. {slide.title}
              </option>
            ))}
            <option value="">At the end, after the problems</option>
          </select>
        </Field>
      </div>
      <div className="mt-4 flex gap-2">
        <button
          type="button"
          className="btn btn-primary"
          disabled={!title.trim() && !body.trim()}
          onClick={() =>
            onSave({
              id: initial?.id ?? `custom-${Date.now().toString(36)}${Math.random().toString(36).slice(2, 6)}`,
              title: title.trim(),
              body,
              notes,
              after: after || null,
            })
          }
        >
          {initial ? "Update slide" : "Add slide"}
        </button>
        <button type="button" className="btn btn-ghost" onClick={onCancel}>
          Cancel
        </button>
      </div>
    </div>
  );
}
