/**
 * A lesson's details: its title, level, status, dates, length, objectives,
 * and notes. Changing the level carries the picked sections across, the way
 * the server does.
 */

import { TIER_LABEL, TierDot } from "../../TierSwitch";
import { TIERS, type Chapter, type Tier } from "../../../lib/api";
import { Field, STATUSES, statusLabel } from "../kit";
import { followTier, type Draft } from "./draft";

export default function DetailsPanel({
  chapter,
  draft,
  onChange,
  placeholderTitle,
  showStatus = true,
}: {
  chapter: Chapter;
  draft: Draft;
  onChange: (patch: Partial<Draft>) => void;
  placeholderTitle: string;
  /** The new-lesson page sets the status with its two create buttons instead. */
  showStatus?: boolean;
}) {
  function pickTier(tier: Tier) {
    if (tier === draft.tier || !chapter.tiers[tier]) return;
    onChange({ tier, ...followTier(draft, draft.tier, tier, chapter) });
  }

  const titleEmpty = !draft.title.trim();

  return (
    <div className="space-y-4">
      <Field label="Title" htmlFor="lesson-title" hint={titleEmpty ? "A lesson needs a title before it saves." : undefined}>
        <input
          id="lesson-title"
          value={draft.title}
          maxLength={200}
          onChange={(event) => onChange({ title: event.target.value })}
          placeholder={placeholderTitle}
          aria-invalid={titleEmpty || undefined}
          className="field"
        />
      </Field>

      <fieldset>
        <legend className="text-[12.5px] font-medium text-ink-3">Level</legend>
        <div role="radiogroup" aria-label="Level" className="mt-1 grid grid-cols-2 gap-1.5 sm:grid-cols-4">
          {TIERS.map((tier) => {
            const info = chapter.tiers[tier];
            const on = tier === draft.tier;
            // A topic written for some levels only isn't missing the others: they aren't its levels.
            const detail = info ? (info.minutes ? `${info.minutes} min` : "Written") : chapter.dedicated ? "Not at this level" : "Not written";
            return (
              <button
                key={tier}
                type="button"
                role="radio"
                aria-checked={on}
                aria-label={`${TIER_LABEL[tier]}, ${detail.toLowerCase()}`}
                disabled={!info}
                onClick={() => pickTier(tier)}
                className={`rounded-lg bg-raise px-2.5 py-2 text-left transition-shadow disabled:opacity-40 ${
                  on ? "shadow-[inset_0_0_0_2px_var(--ink)]" : "shadow-[inset_0_0_0_1px_var(--rule-strong)] hover:shadow-[inset_0_0_0_1px_var(--ink-4)]"
                }`}
              >
                <span className="flex items-center gap-1.5 text-[13px] font-medium text-ink">
                  <TierDot tier={tier} />
                  {TIER_LABEL[tier]}
                </span>
                <span className="mt-0.5 block text-[11.5px] text-ink-4">{detail}</span>
              </button>
            );
          })}
        </div>
        <p className="mt-1 text-[12px] leading-snug text-ink-4">
          Sections the new level shares stay picked. Problems picked at the old level go back to the new level's set.
        </p>
      </fieldset>

      {showStatus && (
        <fieldset>
          <legend className="text-[12.5px] font-medium text-ink-3">Status</legend>
          <div role="radiogroup" aria-label="Status" className="mt-1 inline-flex gap-0.5 rounded-lg bg-chrome p-[3px] shadow-[inset_0_0_0_1px_var(--rule)]">
            {STATUSES.map((status) => (
              <button
                key={status}
                type="button"
                role="radio"
                aria-checked={draft.status === status}
                onClick={() => onChange({ status })}
                className={`min-h-8 rounded-md px-3 text-[13px] font-medium transition-colors ${
                  draft.status === status ? "bg-raise text-ink shadow-[inset_0_0_0_1px_var(--rule-strong)]" : "text-ink-3 hover:text-ink"
                }`}
              >
                {statusLabel(status)}
              </button>
            ))}
          </div>
          <p className="mt-1 text-[12px] leading-snug text-ink-4">Students see planned and taught lessons, never drafts.</p>
        </fieldset>
      )}

      <div className="grid gap-3 sm:grid-cols-3">
        <Field label="Taught on" htmlFor="lesson-date">
          <input
            id="lesson-date"
            type="date"
            value={draft.scheduled_on ?? ""}
            onChange={(event) => onChange({ scheduled_on: event.target.value || null })}
            className="field py-1.5!"
          />
        </Field>
        <Field label="Homework due" htmlFor="lesson-due">
          <input
            id="lesson-due"
            type="date"
            value={draft.due_on ?? ""}
            min={draft.scheduled_on ?? undefined}
            onChange={(event) => onChange({ due_on: event.target.value || null })}
            className="field py-1.5!"
          />
        </Field>
        <Field label="Length, in minutes" htmlFor="lesson-duration">
          <input
            id="lesson-duration"
            type="number"
            min={1}
            max={1440}
            inputMode="numeric"
            value={draft.duration_minutes ?? ""}
            onChange={(event) => {
              const n = Math.round(Number(event.target.value));
              onChange({ duration_minutes: event.target.value && n >= 1 && n <= 1440 ? n : null });
            }}
            className="field py-1.5!"
          />
        </Field>
      </div>

      <Field label="Objectives" htmlFor="lesson-objectives" hint="Students see these at the top of the lesson.">
        <textarea
          id="lesson-objectives"
          rows={3}
          value={draft.objectives}
          maxLength={10000}
          onChange={(event) => onChange({ objectives: event.target.value })}
          placeholder="By the end of the lesson, students can…"
          className="field resize-y"
        />
      </Field>
      <Field label="Note to students" htmlFor="lesson-student-notes" hint="Every student on the lesson sees it.">
        <textarea
          id="lesson-student-notes"
          rows={3}
          value={draft.student_notes}
          maxLength={10000}
          onChange={(event) => onChange({ student_notes: event.target.value })}
          placeholder="Read the first two sections before Thursday."
          className="field resize-y"
        />
      </Field>
      <Field label="Your notes" htmlFor="lesson-teacher-notes" hint="Only you see these. Present mode shows them with the speaker notes.">
        <textarea
          id="lesson-teacher-notes"
          rows={4}
          value={draft.teacher_notes}
          maxLength={10000}
          onChange={(event) => onChange({ teacher_notes: event.target.value })}
          className="field resize-y"
        />
      </Field>
    </div>
  );
}
