/**
 * Who a lesson is for: its class and audience, its members, and how it's
 * tailored for each student it reaches. Every change here saves as soon as
 * it's made, the way it always has.
 */

import { useMemo, useState } from "react";
import { Link } from "react-router-dom";

import Markdown from "../../Markdown";
import { TIER_LABEL } from "../../TierSwitch";
import {
  TIERS,
  api,
  type Chapter,
  type ClassSummary,
  type Lesson,
  type MemberRef,
  type StudentSummary,
  type Tailoring,
  type TeachLesson,
  type TeacherClass,
  type Tier,
} from "../../../lib/api";
import { problemRef, type AnyProblemKind } from "../../../lib/lessons";
import MemberPicker from "../MemberPicker";
import { ErrorLine, Failure, Field, Loading, TierTag, plural, useLoad, type Load } from "../kit";

/** A student the lesson reaches, with the default level their class gives them, if any. */
export type Target = { id: number; name: string; username: string; tier: Tier | null; member: boolean };

export type AudienceData = {
  classes: Load<ClassSummary[]>;
  students: Load<StudentSummary[]>;
  cls: Load<TeacherClass | null>;
  targets: Target[];
  candidates: (MemberRef & { classes?: { id: number; name: string }[] })[];
};

/** Everything the audience panel and the preview's "Preview as" need, loaded once. */
export function useAudience(lesson: Lesson): AudienceData {
  const classes = useLoad(() => api.classes().catch(() => [] as ClassSummary[]), []);
  const students = useLoad(() => api.students().catch(() => [] as StudentSummary[]), []);
  const cls = useLoad(
    () => (lesson.class_id === null ? Promise.resolve(null) : api.teacherClass(lesson.class_id)),
    [lesson.class_id],
  );
  const candidates = useMemo(() => {
    const byId = new Map<number, MemberRef & { classes?: { id: number; name: string }[] }>();
    for (const student of students.data ?? []) byId.set(student.id, student);
    for (const member of lesson.members) if (!byId.has(member.id)) byId.set(member.id, member);
    return [...byId.values()].sort((a, b) => (a.name || a.username).localeCompare(b.name || b.username));
  }, [students.data, lesson.members]);

  const memberIds = lesson.members.map((member) => member.id);
  const classStudents = lesson.audience === "class" ? (cls.data?.students ?? []) : [];
  const targets: Target[] = classStudents.map((student) => ({
    id: student.id,
    name: student.name,
    username: student.username,
    tier: student.tier,
    member: memberIds.includes(student.id),
  }));
  for (const member of lesson.members) {
    if (!targets.some((target) => target.id === member.id)) {
      const inClass = cls.data?.students.find((student) => student.id === member.id);
      targets.push({ ...member, tier: inClass?.tier ?? null, member: true });
    }
  }
  return { classes, students, cls, targets, candidates };
}

export default function AudiencePanel({
  lesson,
  chapter,
  data,
  setLesson,
}: {
  lesson: Lesson;
  chapter: Chapter | null;
  data: AudienceData;
  setLesson: (update: (current: TeachLesson) => TeachLesson) => void;
}) {
  const { classes, cls, targets, candidates } = data;
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);
  const [adding, setAdding] = useState(false);
  const memberIds = lesson.members.map((member) => member.id);

  async function run(action: () => Promise<Lesson>) {
    setBusy(true);
    setError(null);
    try {
      const saved = await action();
      // Only who the lesson is for comes back into the page; the draft of the
      // rest stays as the teacher left it.
      setLesson((current) => ({
        ...current,
        class_id: saved.class_id,
        class_name: saved.class_name,
        audience: saved.audience,
        members: saved.members,
        position: saved.position,
        progress_summary: saved.progress_summary,
      }));
    } catch (caught) {
      setError(caught);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="space-y-8">
      <section aria-labelledby="audience-title">
        <h3 id="audience-title" className="text-[14px] font-semibold text-ink">
          Who sees it
        </h3>
        <div className="mt-2 space-y-3">
          <Field label="Class" htmlFor="lesson-class" hint="A lesson without a class reaches only the students you add.">
            <select
              id="lesson-class"
              value={lesson.class_id ?? ""}
              disabled={busy || !classes.data}
              onChange={(event) => {
                const next = event.target.value ? Number(event.target.value) : null;
                void run(() => api.updateLesson(lesson.id, next === null ? { class_id: null, audience: "selected" } : { class_id: next }));
              }}
              className="field py-1.5!"
            >
              <option value="">No class</option>
              {(classes.data ?? []).map((entry) => (
                <option key={entry.id} value={entry.id}>
                  {entry.name}
                </option>
              ))}
            </select>
          </Field>
          {lesson.class_id !== null && (
            <fieldset>
              <legend className="text-[12.5px] font-medium text-ink-3">In the class</legend>
              <div className="mt-1 space-y-1">
                {(
                  [
                    ["class", `Everyone in ${lesson.class_name ?? "the class"}`],
                    ["selected", "Only the students listed below"],
                  ] as const
                ).map(([value, label]) => (
                  <label key={value} className="flex min-h-9 cursor-pointer items-center gap-2.5 text-[13.5px] text-ink-2">
                    <input
                      type="radio"
                      name="audience"
                      checked={lesson.audience === value}
                      disabled={busy}
                      onChange={() => void run(() => api.updateLesson(lesson.id, { audience: value }))}
                      className="size-4 accent-[var(--accent)]"
                    />
                    {label}
                  </label>
                ))}
              </div>
            </fieldset>
          )}
        </div>
      </section>

      <section aria-labelledby="members-title">
        <div className="flex flex-wrap items-baseline gap-x-3 gap-y-1">
          <h3 id="members-title" className="text-[14px] font-semibold text-ink">
            {lesson.audience === "class" ? "Also shared with" : "Students"}
          </h3>
          <span className="text-[12.5px] tabular-nums text-ink-4">{lesson.members.length}</span>
          <span className="flex-1" />
          {candidates.length > 0 && (
            <button type="button" className="btn btn-secondary min-h-8!" aria-expanded={adding} onClick={() => setAdding((v) => !v)}>
              {adding ? "Done" : "Add or remove"}
            </button>
          )}
        </div>
        <p className="mt-1 text-[12.5px] leading-snug text-ink-3">
          Anyone who opens the share link is added here. They see the lesson even if they aren't in its class.
        </p>
        {adding ? (
          <div className="mt-3">
            <MemberPicker students={candidates} selected={memberIds} disabled={busy} onChange={(ids) => void run(() => api.setMembers(lesson.id, ids))} />
          </div>
        ) : lesson.members.length === 0 ? (
          <p className="mt-2 text-[13px] text-ink-3">{candidates.length === 0 ? "No one yet. Send the share link to get started." : "No one yet."}</p>
        ) : (
          <ul className="mt-2 flex flex-wrap gap-1.5">
            {lesson.members.map((member) => (
              <li
                key={member.id}
                className="inline-flex items-center gap-1 rounded-full bg-chrome py-0.5 pl-3 pr-1 text-[13px] text-ink-2 shadow-[inset_0_0_0_1px_var(--rule)]"
              >
                <Link to={`/teach/students/${member.id}`} className="hover:text-accent">
                  {member.name || member.username}
                </Link>
                <button
                  type="button"
                  disabled={busy}
                  aria-label={`Remove ${member.name || member.username}`}
                  title="Remove"
                  onClick={() => void run(() => api.setMembers(lesson.id, memberIds.filter((id) => id !== member.id)))}
                  className="inline-flex size-6 items-center justify-center rounded-full text-ink-4 hover:bg-[color-mix(in_oklab,var(--ink)_8%,transparent)] hover:text-ink"
                >
                  <span aria-hidden>×</span>
                </button>
              </li>
            ))}
          </ul>
        )}
        {error ? (
          <div className="mt-2">
            <ErrorLine error={error} />
          </div>
        ) : null}
      </section>

      <section aria-labelledby="tailoring-title">
        <h3 id="tailoring-title" className="text-[14px] font-semibold text-ink">
          Tailoring
        </h3>
        {cls.error && !cls.data ? (
          <Failure error={cls.error} onRetry={cls.reload} />
        ) : lesson.class_id !== null && !cls.data ? (
          <Loading label="Loading the students…" />
        ) : targets.length === 0 ? (
          <p className="mt-1 text-[13px] leading-snug text-ink-3">
            Once students join, you can give any of them a different level, a note, or extra problems.
          </p>
        ) : (
          <div>
            <p className="mt-1 text-[12.5px] leading-snug text-ink-3">
              Give a student a different level, a note of their own, extra problems, or leave the lesson out for them.
            </p>
            <ul className="mt-2 border-t border-rule">
              {targets.map((student) => (
                <TailoringRow
                  key={student.id}
                  lesson={lesson}
                  student={student}
                  chapter={chapter}
                  current={lesson.tailoring.find((entry) => entry.user_id === student.id) ?? null}
                  onSaved={(next) =>
                    setLesson((current) => {
                      const rest = current.tailoring.filter((entry) => entry.user_id !== student.id);
                      return { ...current, tailoring: next ? [...rest, next] : rest };
                    })
                  }
                />
              ))}
            </ul>
          </div>
        )}
      </section>
    </div>
  );
}

const KIND_NAME: Record<AnyProblemKind, string> = { classwork: "Classwork", homework: "Homework", practice: "Practice pool" };

function TailoringRow({
  lesson,
  student,
  chapter,
  current,
  onSaved,
}: {
  lesson: Lesson;
  student: Target;
  chapter: Chapter | null;
  current: Tailoring | null;
  onSaved: (next: Tailoring | null) => void;
}) {
  const [note, setNote] = useState(current?.note ?? "");
  const [open, setOpen] = useState(false);
  const [state, setState] = useState<"idle" | "saving" | "saved">("idle");
  const [error, setError] = useState<unknown>(null);
  const name = student.name || student.username;

  const tailored: Tailoring = current ?? { user_id: student.id, tier: null, note: "", skip: false, extra_problems: [] };
  const available = chapter?.available ?? TIERS.slice();
  const chosen = tailored.tier ?? student.tier ?? lesson.tier;
  const effective = available.includes(chosen) ? chosen : lesson.tier;

  async function save(patch: Partial<Omit<Tailoring, "user_id">>) {
    const next = { ...tailored, ...patch };
    setState("saving");
    setError(null);
    try {
      const saved = await api.tailor(lesson.id, student.id, {
        tier: next.tier,
        note: next.note,
        skip: next.skip,
        extra_problems: next.extra_problems,
      });
      onSaved(saved && typeof saved === "object" && "user_id" in saved ? saved : next);
      setState("saved");
      window.setTimeout(() => setState("idle"), 1400);
    } catch (caught) {
      setError(caught);
      setState("idle");
    }
  }

  async function clear() {
    setState("saving");
    setError(null);
    try {
      await api.untailor(lesson.id, student.id);
      onSaved(null);
      setNote("");
      setState("idle");
    } catch (caught) {
      setError(caught);
      setState("idle");
    }
  }

  // Extra problems can come from any level of the chapter, so a student
  // reading below the class can still get the harder set, and the other
  // way. An extra pool problem joins the student's pool.
  const groups: { tier: Tier; kind: AnyProblemKind; titles: string[] }[] = [];
  if (chapter) {
    for (const tier of chapter.available) {
      for (const kind of ["classwork", "homework", "practice"] as AnyProblemKind[]) {
        const list = chapter.tiers[tier]?.problems[kind] ?? [];
        if (list.length) groups.push({ tier, kind, titles: list.map((problem) => problem.title) });
      }
    }
  }

  return (
    <li className={`border-b border-rule py-3 ${tailored.skip ? "bg-chrome" : ""}`}>
      <div className="flex flex-wrap items-center gap-x-3 gap-y-2">
        <div className="min-w-[8rem] flex-1">
          <p className="text-[13.5px] font-medium text-ink">{name}</p>
          <p className="mt-0.5 text-[12px] text-ink-3">
            {tailored.skip ? (
              "Won't see this lesson"
            ) : (
              <>
                Sees it at <TierTag tier={effective} />
                {tailored.extra_problems.length > 0 && ` · ${plural(tailored.extra_problems.length, "extra problem")}`}
              </>
            )}
          </p>
          {!tailored.skip && effective !== lesson.tier && (
            <p className="mt-1 text-[12px] text-ink-3">
              This lesson is set at {TIER_LABEL[lesson.tier]}, so {name} gets the default sections, problems, and slides for{" "}
              {TIER_LABEL[effective]} instead of your picks. Extra problems still apply.
            </p>
          )}
        </div>
        <label htmlFor={`tailor-tier-${student.id}`} className="sr-only">
          Level for {name}
        </label>
        <select
          id={`tailor-tier-${student.id}`}
          aria-label={`Level for ${name}`}
          value={tailored.tier ?? ""}
          onChange={(event) => void save({ tier: (event.target.value || null) as Tier | null })}
          className="field w-44! py-1.5!"
        >
          <option value="">{student.tier ? `Their default (${TIER_LABEL[student.tier]})` : `Lesson's level (${TIER_LABEL[lesson.tier]})`}</option>
          {TIERS.map((tier) => (
            <option key={tier} value={tier} disabled={!available.includes(tier)}>
              {TIER_LABEL[tier]}
              {!available.includes(tier) && chapter?.dedicated ? " (not at this level)" : ""}
            </option>
          ))}
        </select>
        <label className="flex min-h-9 items-center gap-2 text-[13px] text-ink-2">
          <input type="checkbox" checked={tailored.skip} onChange={(event) => void save({ skip: event.target.checked })} className="accent-[var(--accent)]" />
          Skip
        </label>
      </div>
      <input
        aria-label={`Note for ${name}`}
        value={note}
        maxLength={2000}
        placeholder="A note only this student sees"
        onChange={(event) => setNote(event.target.value)}
        onBlur={() => {
          if (note !== tailored.note) void save({ note });
        }}
        className="field mt-2 py-1.5!"
      />

      <div className="mt-2 flex flex-wrap items-center gap-2">
        <button
          type="button"
          className="btn btn-ghost min-h-7! px-2! text-[12.5px]!"
          aria-expanded={open}
          onClick={() => setOpen((v) => !v)}
          disabled={!chapter || groups.length === 0}
        >
          {open ? "Hide extra problems" : "Extra problems"}
        </button>
        {current && (
          <button type="button" className="btn btn-ghost min-h-7! px-2! text-[12.5px]!" onClick={clear}>
            Reset
          </button>
        )}
        <span className="text-[12px] text-ink-4" aria-live="polite">
          {state === "saving" ? "Saving…" : state === "saved" ? "Saved" : ""}
        </span>
      </div>
      {error ? <ErrorLine error={error} /> : null}

      {open && chapter && (
        <div className="mt-2 max-h-80 space-y-3 overflow-y-auto overscroll-contain rounded-lg bg-chrome p-3 shadow-[inset_0_0_0_1px_var(--rule)]">
          {groups.map((group) => (
            <div key={`${group.tier}-${group.kind}`} className="min-w-0">
              <p className="flex items-center gap-2 text-[12px] font-semibold text-ink-3">
                <TierTag tier={group.tier} />
                <span>{KIND_NAME[group.kind]}</span>
              </p>
              <ul className="mt-1 space-y-1">
                {group.titles.map((title, index) => {
                  const ref = problemRef(group.tier, group.kind, index);
                  const on = tailored.extra_problems.includes(ref);
                  return (
                    <li key={ref}>
                      <label className="flex cursor-pointer items-start gap-2 text-[13px] leading-snug text-ink-2">
                        <input
                          type="checkbox"
                          checked={on}
                          onChange={() =>
                            void save({
                              extra_problems: on ? tailored.extra_problems.filter((entry) => entry !== ref) : [...tailored.extra_problems, ref],
                            })
                          }
                          className="mt-0.5 accent-[var(--accent)]"
                        />
                        <span className="w-5 shrink-0 tabular-nums text-ink-4">{index + 1}</span>
                        <span className="min-w-0 flex-1">
                          <Markdown variant="inline">{title}</Markdown>
                        </span>
                      </label>
                    </li>
                  );
                })}
              </ul>
            </div>
          ))}
        </div>
      )}
    </li>
  );
}
