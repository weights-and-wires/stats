/**
 * A lesson the way a student sees it, drawn from the editor's unsaved draft:
 * the objectives and notes, the lecture (cut to the kept slides while the
 * tier has no authored deck), the chosen sections and deep sections, and the problems with the pool as the student
 * meets it. It reads the same fields the student's lesson page does, so what
 * the teacher sees here is what the student gets.
 */

import { forwardRef, useMemo } from "react";

import CheckYourself from "../../CheckYourself";
import LecturePlayer from "../../LecturePlayer";
import Markdown from "../../Markdown";
import Problems from "../../Problems";
import { TIER_LABEL } from "../../TierSwitch";
import { tierSlides, type Chapter, type Problem, type ProblemKind, type ProblemRef, type Tier } from "../../../lib/api";
import { pickSections, readingLabel, resolveRef, shownLectureSections } from "../../../lib/lessons";
import { TierTag, formatDate } from "../kit";
import { chosenPractice, chosenProblems, followTier, tierParts, type Draft } from "./draft";

/** A student to preview the lesson as, with their tailoring applied. */
export type PreviewAs = { name: string; tier: Tier | null; note: string; extra: ProblemRef[]; skip: boolean };

type Props = {
  chapter: Chapter;
  draft: Draft;
  /** The class's name, or who the lesson is for. */
  context: string;
  as?: PreviewAs | null;
};

const StudentPreview = forwardRef<HTMLDivElement, Props>(function StudentPreview({ chapter, draft, context, as }, ref) {
  // A tailored student reads at their own level, the way the server shapes
  // it: they get that level's default sections (every core section) and
  // its whole set of slides and lecture, and problems and pool refs picked at the
  // lesson's level go (back to everything at the student's level when none
  // is left, though an empty pool stays empty). The running time is the
  // student's level's.
  const tier = as?.tier && chapter.tiers[as.tier] ? as.tier : draft.tier;
  const view = useMemo(() => {
    if (tier === draft.tier) return draft;
    return { ...draft, ...followTier(draft, draft.tier, tier, chapter), sections: null, hidden_slides: [], tier };
  }, [chapter, draft, tier]);
  const minutes = tier === draft.tier ? draft.duration_minutes : (chapter.tiers[tier]?.minutes ?? chapter.minutes[tier] ?? draft.duration_minutes);
  const parts = tierParts(chapter, tier);
  const body = chapter.tiers[tier];
  const text = useMemo(() => (body ? pickSections(body.body, view.sections) : ""), [body, view.sections]);
  const deepText = useMemo(() => (body?.deep ? pickSections(body.deep.body, view.sections, true) : ""), [body, view.sections]);

  const { problems, refs } = useMemo(() => {
    const out: Record<ProblemKind, Problem[]> = { classwork: [], homework: [], practice: [] };
    const outRefs: Record<ProblemKind, ProblemRef[]> = { classwork: [], homework: [], practice: [] };
    const extra = as?.extra ?? [];
    let pool = chosenPractice(view, parts);
    const extraPool = extra.filter((r) => r.split(":")[1] === "practice");
    if (extraPool.length) pool = [...new Set([...pool, ...extraPool])];
    if (!view.practice_more) pool = pool.slice(0, view.practice_visible);
    const set = [...new Set([...chosenProblems(view, parts), ...extra.filter((r) => r.split(":")[1] !== "practice")])];
    for (const r of [...set, ...pool]) {
      const found = resolveRef(chapter, r);
      if (!found || outRefs[found.kind].includes(r)) continue;
      out[found.kind].push(found.problem);
      outRefs[found.kind].push(r);
    }
    return { problems: out, refs: outRefs };
  }, [as?.extra, chapter, parts, view]);

  const lecture = chapter.lectures[tier] ?? null;
  const kept = shownLectureSections(lecture, tierSlides(chapter, tier), (id) => !view.hidden_slides.includes(id));
  const whole = view.sections === null;
  const level = TIER_LABEL[tier].toLowerCase();

  if (as?.skip) {
    return (
      <div ref={ref} className="rounded-lg bg-chrome px-5 py-10 text-center shadow-[inset_0_0_0_1px_var(--rule)]">
        <p className="text-[14.5px] font-medium text-ink">{as.name} won't see this lesson</p>
        <p className="mt-1 text-[13px] text-ink-3">You set it to Skip for them.</p>
      </div>
    );
  }

  return (
    <div ref={ref} data-tier={tier}>
      <p className="flex flex-wrap items-center gap-x-2 gap-y-1 text-[12.5px] text-ink-3">
        <TierTag tier={tier} />
        {context && (
          <>
            <span className="text-ink-4">·</span>
            {context}
          </>
        )}
        {draft.scheduled_on && (
          <>
            <span className="text-ink-4">·</span>
            {formatDate(draft.scheduled_on)}
          </>
        )}
        {minutes ? (
          <>
            <span className="text-ink-4">·</span>
            {minutes} min
          </>
        ) : null}
      </p>
      <h2 className="mt-1.5 font-serif text-[1.85rem] font-semibold leading-tight tracking-[-0.015em] text-ink text-balance">
        {draft.title || chapter.title}
      </h2>
      {draft.title && draft.title !== chapter.title && <p className="mt-1 text-[13.5px] text-ink-3">From the chapter {chapter.title}</p>}
      {draft.due_on && (
        <p className="mt-3 inline-flex items-center gap-1.5 rounded-full bg-[color-mix(in_oklab,var(--warn)_10%,transparent)] px-2.5 py-0.5 text-[12.5px] font-medium text-warn shadow-[inset_0_0_0_1px_color-mix(in_oklab,var(--warn)_30%,transparent)]">
          Homework due {formatDate(draft.due_on)}
        </p>
      )}

      {(draft.objectives.trim() || draft.student_notes.trim() || as?.note) && (
        <div className="mt-5 space-y-3">
          {draft.objectives.trim() && (
            <aside className="rounded-lg bg-chrome px-4 py-3 shadow-[inset_0_0_0_1px_var(--rule)]">
              <p className="text-[12.5px] font-semibold text-ink">What this lesson is for</p>
              <div className="mt-1 text-[14px] leading-snug text-ink-2">
                <Markdown variant="plain">{draft.objectives}</Markdown>
              </div>
            </aside>
          )}
          {draft.student_notes.trim() && (
            <aside className="rounded-lg bg-chrome px-4 py-3 shadow-[inset_0_0_0_1px_var(--rule)]">
              <p className="text-[12.5px] font-semibold text-ink">From your teacher</p>
              <div className="mt-1 text-[14px] leading-snug text-ink-2">
                <Markdown variant="plain">{draft.student_notes}</Markdown>
              </div>
            </aside>
          )}
          {as?.note && (
            <aside className="callout callout-key">
              <div className="callout-label">A note for you</div>
              <p className="text-[14px] leading-snug text-ink">{as.note}</p>
            </aside>
          )}
        </div>
      )}

      {lecture && kept.length > 0 && (
        <section className="mt-6">
          <p className="mb-2 text-[13px] font-semibold text-ink">
            The lecture{kept.length < lecture.sections.length ? `: ${kept.length} of ${lecture.sections.length} sections` : ""}
          </p>
          <LecturePlayer key={kept.join(",")} lecture={lecture} only={kept.length < lecture.sections.length ? kept : null} />
        </section>
      )}

      {!body ? (
        <p className="mt-8 text-[14px] text-ink-3">This chapter isn't written at the {level} level.</p>
      ) : (
        <>
          <p className="mt-8 border-t border-rule-strong pt-3 text-[13px] font-semibold text-ink">
            {readingLabel(body, view.sections, level)}
          </p>
          {whole && chapter.opening && (
            <div className="mt-6">
              <Markdown variant="opening">{chapter.opening}</Markdown>
            </div>
          )}
          {text.trim() ? (
            <div className="mt-6">
              <Markdown>{text}</Markdown>
            </div>
          ) : (
            !deepText.trim() && <p className="mt-6 text-[14px] text-ink-3">This lesson sets no reading. The problems are below.</p>
          )}
          {whole && <CheckYourself questions={body.questions} />}
          {deepText.trim() && (
            <section className="mt-12 border-t-2 border-rule-strong pt-6">
              <h3 className="font-serif text-[1.45rem] font-semibold text-ink">Going deeper</h3>
              <p className="mt-1 text-[13.5px] text-ink-3">Your teacher added these sections from beyond the core text.</p>
              <div className="mt-6">
                <Markdown variant="deep">{deepText}</Markdown>
              </div>
            </section>
          )}
        </>
      )}

      <Problems
        key={`${view.practice_visible}-${view.practice_more}`}
        problems={problems}
        refs={refs}
        practiceVisible={view.practice_visible}
        practiceMore={view.practice_more}
        homeworkNote={
          draft.due_on ? <span className="font-medium text-ink-2">Homework due {formatDate(draft.due_on)}</span> : null
        }
      />
    </div>
  );
});

export default StudentPreview;
