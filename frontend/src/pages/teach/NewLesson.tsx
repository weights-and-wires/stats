/**
 * The lesson wizard. A teacher makes a lesson in three choices, a chapter at a
 * level, who it's for, and optionally what to leave out, and leaves with a
 * link to send. It's one page that opens up as they go rather than a set of
 * steps, so a phone never loses what was picked, and every choice after the
 * chapter has a sensible default.
 *
 * Other pages deep-link here with `?chapter=SLUG&tier=T&student=ID&class=ID`.
 */

import { useMemo, useState, type ReactNode } from "react";
import { Link, useSearchParams } from "react-router-dom";

import Markdown from "../../components/Markdown";
import MemberPicker from "../../components/teach/MemberPicker";
import TeachNav from "../../components/teach/TeachNav";
import { TIER_LABEL, TierDot } from "../../components/TierSwitch";
import {
  ErrorLine,
  Failure,
  Field,
  Loading,
  Page,
  RequireRole,
  loadChapter,
  plural,
  useLoad,
} from "../../components/teach/kit";
import { ShareCard, audienceText } from "../../components/teach/share";
import {
  TIERS,
  api,
  type ChapterOverview,
  type ClassSummary,
  type Lesson,
  type NewLessonV2,
  type ProblemRef,
  type StudentSummary,
  type Tier,
} from "../../lib/api";
import { problemRef, type ProblemKind } from "../../lib/lessons";
import { splitPart } from "../../lib/parts";

type Who = "students" | "class" | "link";

export default function NewLesson() {
  return (
    <RequireRole role="teacher">
      <Wizard />
    </RequireRole>
  );
}

function Wizard() {
  const overview = useLoad(() => api.overview(), []);
  // A failure to load the students or classes shouldn't block making a lesson
  // for anyone with the link, so both fall back to empty lists.
  const students = useLoad(() => api.students().catch(() => [] as StudentSummary[]), []);
  const classes = useLoad(() => api.classes().catch(() => [] as ClassSummary[]), []);
  const [created, setCreated] = useState<Lesson | null>(null);
  const [round, setRound] = useState(0);

  if (overview.error && !overview.data) return <Failure error={overview.error} onRetry={overview.reload} />;
  if (!overview.data || !students.data || !classes.data) return <Loading label="Getting the chapters ready…" />;

  return (
    <Page>
      <TeachNav />
      {created ? (
        <Done
          lesson={created}
          onChange={setCreated}
          onAnother={() => {
            setCreated(null);
            setRound((n) => n + 1);
          }}
        />
      ) : (
        <Form
          key={round}
          chapters={overview.data.chapters}
          students={students.data}
          classes={classes.data}
          onCreated={setCreated}
        />
      )}
    </Page>
  );
}

/** A level's size, as the teacher plans around it. */
function tierFacts(chapter: ChapterOverview, tier: Tier): string {
  const info = chapter.tiers[tier];
  if (!info) return "Not written";
  return [
    info.minutes ? `${info.minutes} min` : null,
    plural(info.sections.length, "section"),
    plural(info.classwork + info.homework, "problem"),
  ]
    .filter(Boolean)
    .join(" · ");
}

function defaultTier(chapter: ChapterOverview, ...wanted: (Tier | null | undefined)[]): Tier {
  for (const tier of [...wanted, "undergrad" as Tier]) {
    if (tier && chapter.tiers[tier]) return tier;
  }
  return TIERS.find((tier) => chapter.tiers[tier]) ?? "undergrad";
}

function Form({
  chapters,
  students,
  classes,
  onCreated,
}: {
  chapters: ChapterOverview[];
  students: StudentSummary[];
  classes: ClassSummary[];
  onCreated: (lesson: Lesson) => void;
}) {
  const [params] = useSearchParams();
  const wantTier = params.get("tier");
  const paramTier = (TIERS as readonly string[]).includes(wantTier ?? "") ? (wantTier as Tier) : null;
  const paramStudent = Number(params.get("student")) || null;
  const paramClass = Number(params.get("class")) || null;

  const initialChapter = chapters.find((chapter) => chapter.slug === params.get("chapter")) ?? null;
  const initialClass = classes.find((entry) => entry.id === paramClass) ?? null;

  const [slug, setSlug] = useState<string | null>(initialChapter?.slug ?? null);
  const [tier, setTier] = useState<Tier>(() =>
    initialChapter ? defaultTier(initialChapter, paramTier, initialClass?.default_tier) : (paramTier ?? "undergrad"),
  );
  const [who, setWho] = useState<Who>(
    initialClass ? "class" : paramStudent || students.length > 0 ? "students" : "link",
  );
  const [memberIds, setMemberIds] = useState<number[]>(
    paramStudent && students.some((student) => student.id === paramStudent) ? [paramStudent] : [],
  );
  const [classId, setClassId] = useState<number | null>(initialClass?.id ?? classes[0]?.id ?? null);
  const [title, setTitle] = useState(initialChapter?.title ?? "");
  const [titleTouched, setTitleTouched] = useState(false);
  const [date, setDate] = useState("");
  const [note, setNote] = useState("");
  const [sections, setSections] = useState<string[] | null>(null);
  const [problems, setProblems] = useState<ProblemRef[] | null>(null);
  const [narrowing, setNarrowing] = useState(false);
  const [busy, setBusy] = useState<"planned" | "draft" | null>(null);
  const [error, setError] = useState<unknown>(null);

  const chapter = chapters.find((entry) => entry.slug === slug) ?? null;
  const chosenClass = classes.find((entry) => entry.id === classId) ?? null;

  function pickChapter(next: ChapterOverview) {
    setSlug(next.slug);
    setTier((current) => defaultTier(next, current, who === "class" ? chosenClass?.default_tier : null));
    if (!titleTouched) setTitle(next.title);
    setSections(null);
    setProblems(null);
  }

  function pickTier(next: Tier) {
    setTier(next);
    setSections(null);
    setProblems(null);
  }

  const needsMembers = who === "students" && students.length > 0 && memberIds.length === 0;
  const needsClass = who === "class" && !chosenClass;
  const ready = !!chapter && !!chapter.tiers[tier] && !needsMembers && !needsClass;

  async function create(status: "planned" | "draft") {
    if (!chapter || !ready) return;
    setBusy(status);
    setError(null);
    const body: NewLessonV2 = {
      chapter_slug: chapter.slug,
      tier,
      title: title.trim() || chapter.title,
      status,
      scheduled_on: date || null,
      student_notes: note.trim(),
      sections,
      problems,
      ...(who === "class"
        ? { class_id: chosenClass!.id, audience: "class" as const }
        : { class_id: null, audience: "selected" as const, member_ids: who === "students" ? memberIds : [] }),
    };
    try {
      onCreated(await api.createLesson(body));
    } catch (caught) {
      setError(caught);
      setBusy(null);
    }
  }

  return (
    <div>
      <header>
        <h1 className="font-serif text-[1.9rem] font-semibold leading-tight tracking-[-0.015em] text-ink">New lesson</h1>
        <p className="mt-1 text-[14px] leading-snug text-ink-3">
          Pick a chapter and who it's for. You get a link to send your students.
        </p>
      </header>

      <Step n={1} title="Chapter and level">
        <ChapterPicker chapters={chapters} chosen={chapter} onPick={pickChapter} onClear={() => setSlug(null)} />
        {chapter && (
          <div role="radiogroup" aria-label="Level" className="mt-3 grid grid-cols-2 gap-2 sm:grid-cols-4">
            {TIERS.map((option) => {
              const written = !!chapter.tiers[option];
              const on = option === tier;
              return (
                <button
                  key={option}
                  type="button"
                  role="radio"
                  aria-checked={on}
                  disabled={!written}
                  onClick={() => pickTier(option)}
                  className={`rounded-lg px-3 py-2.5 text-left transition-colors disabled:opacity-40 ${
                    on
                      ? "bg-raise shadow-[inset_0_0_0_2px_var(--ink)]"
                      : "bg-raise shadow-[inset_0_0_0_1px_var(--rule-strong)] hover:shadow-[inset_0_0_0_1px_var(--ink-4)]"
                  }`}
                >
                  <span className="flex items-center gap-1.5 text-[13.5px] font-medium text-ink">
                    <TierDot tier={option} />
                    {TIER_LABEL[option]}
                  </span>
                  <span className="mt-0.5 block text-[12px] leading-snug text-ink-3">{tierFacts(chapter, option)}</span>
                </button>
              );
            })}
          </div>
        )}
      </Step>

      {chapter && (
        <>
          <Step n={2} title="Who it's for">
            <div role="radiogroup" aria-label="Who it's for" className="grid gap-2 sm:grid-cols-3">
              <Choice on={who === "students"} onClick={() => setWho("students")} title="Specific students">
                Only the students you pick, plus anyone who opens the link.
              </Choice>
              <Choice on={who === "class"} onClick={() => setWho("class")} title="A class">
                Everyone in the class, now and later.
              </Choice>
              <Choice on={who === "link"} onClick={() => setWho("link")} title="Anyone with the link">
                Nobody is added. Whoever opens the link joins.
              </Choice>
            </div>

            <div className="mt-3">
              {who === "students" &&
                (students.length === 0 ? (
                  <Hint>
                    You don't have any students yet. Create the lesson and send the link: anyone who opens it can join,
                    and they appear in your students list.
                  </Hint>
                ) : (
                  <>
                    <MemberPicker students={students} selected={memberIds} onChange={setMemberIds} />
                    {needsMembers && (
                      <p className="mt-2 text-[12.5px] text-ink-3">
                        Pick at least one student, or choose Anyone with the link.
                      </p>
                    )}
                  </>
                ))}
              {who === "class" &&
                (classes.length === 0 ? (
                  <Hint>
                    You don't have a class yet.{" "}
                    <Link to="/teach?tab=classes" className="text-accent underline decoration-1 underline-offset-[3px]">
                      Create a class
                    </Link>
                    , or pick specific students instead.
                  </Hint>
                ) : (
                  <Field label="Class" htmlFor="new-lesson-class">
                    <select
                      id="new-lesson-class"
                      value={classId ?? ""}
                      onChange={(event) => setClassId(Number(event.target.value))}
                      className="field py-1.5! sm:max-w-sm"
                    >
                      {classes.map((entry) => (
                        <option key={entry.id} value={entry.id}>
                          {entry.name} ({plural(entry.students, "student")})
                        </option>
                      ))}
                    </select>
                  </Field>
                ))}
              {who === "link" && <Hint>Send the link to whoever should have it. You can add students by name later.</Hint>}
            </div>
          </Step>

          <Step n={3} title="Details" optional>
            <div className="grid gap-3 sm:grid-cols-[minmax(0,1fr)_11rem]">
              <Field label="Title" htmlFor="new-lesson-title">
                <input
                  id="new-lesson-title"
                  value={title}
                  maxLength={200}
                  onChange={(event) => {
                    setTitle(event.target.value);
                    setTitleTouched(true);
                  }}
                  placeholder={chapter.title}
                  className="field py-1.5!"
                />
              </Field>
              <Field label="Date" htmlFor="new-lesson-date">
                <input
                  id="new-lesson-date"
                  type="date"
                  value={date}
                  onChange={(event) => setDate(event.target.value)}
                  className="field py-1.5!"
                />
              </Field>
              <Field label="Note to students" htmlFor="new-lesson-note" className="sm:col-span-2">
                <textarea
                  id="new-lesson-note"
                  rows={2}
                  value={note}
                  maxLength={4000}
                  onChange={(event) => setNote(event.target.value)}
                  placeholder="Read the first two sections before Thursday."
                  className="field resize-y"
                />
              </Field>
            </div>

            <div className="mt-4 rounded-lg bg-chrome shadow-[inset_0_0_0_1px_var(--rule)]">
              <button
                type="button"
                aria-expanded={narrowing}
                onClick={() => setNarrowing((v) => !v)}
                className="flex w-full items-center gap-3 px-3.5 py-3 text-left"
              >
                <span className="min-w-0 flex-1">
                  <span className="block text-[13.5px] font-medium text-ink">Sections and problems</span>
                  <span className="block text-[12.5px] text-ink-3">
                    <ContentSummary chapter={chapter} tier={tier} sections={sections} problems={problems} />
                  </span>
                </span>
                <span className="text-[13px] text-accent">{narrowing ? "Done" : "Choose"}</span>
              </button>
              {narrowing && (
                <div className="border-t border-rule px-3.5 pb-4 pt-3">
                  <Narrow
                    chapter={chapter}
                    tier={tier}
                    sections={sections}
                    problems={problems}
                    onSections={setSections}
                    onProblems={setProblems}
                  />
                </div>
              )}
            </div>
          </Step>

          <div className="mt-8 border-t border-rule pt-5">
            <p className="text-[13px] leading-snug text-ink-3">
              {TIER_LABEL[tier]} · {chapter.title} ·{" "}
              {who === "class"
                ? chosenClass
                  ? `Everyone in ${chosenClass.name}`
                  : "Pick a class"
                : who === "students" && memberIds.length > 0
                  ? audienceText({
                      audience: "selected",
                      class_name: null,
                      members: students.filter((student) => memberIds.includes(student.id)),
                    })
                  : "Anyone with the link"}
            </p>
            <div className="mt-3">
              <ErrorLine error={error} />
            </div>
            <div className="mt-3 flex flex-wrap items-center gap-2">
              <button
                type="button"
                className="btn btn-primary min-h-10! px-5! text-[14px]!"
                disabled={!ready || busy !== null}
                onClick={() => create("planned")}
              >
                {busy === "planned" ? "Creating…" : "Create and get link"}
              </button>
              <button type="button" className="btn btn-ghost" disabled={!ready || busy !== null} onClick={() => create("draft")}>
                {busy === "draft" ? "Saving…" : "Save as draft"}
              </button>
            </div>
            <p className="mt-2 text-[12px] text-ink-4">A draft stays hidden from students until you publish it.</p>
          </div>
        </>
      )}
    </div>
  );
}

function Step({ n, title, optional = false, children }: { n: number; title: string; optional?: boolean; children: ReactNode }) {
  return (
    <section aria-labelledby={`step-${n}`} className="mt-7">
      <h2 id={`step-${n}`} className="flex items-baseline gap-2.5 text-[15px] font-semibold text-ink">
        <span className="inline-flex size-6 shrink-0 items-center justify-center rounded-full bg-sunk text-[12.5px] tabular-nums text-ink-2 shadow-[inset_0_0_0_1px_var(--rule-strong)]">
          {n}
        </span>
        {title}
        {optional && <span className="text-[12.5px] font-normal text-ink-4">Optional</span>}
      </h2>
      <div className="mt-3">{children}</div>
    </section>
  );
}

function Choice({ on, onClick, title, children }: { on: boolean; onClick: () => void; title: string; children: ReactNode }) {
  return (
    <button
      type="button"
      role="radio"
      aria-checked={on}
      onClick={onClick}
      className={`rounded-lg bg-raise px-3.5 py-3 text-left transition-shadow ${
        on ? "shadow-[inset_0_0_0_2px_var(--ink)]" : "shadow-[inset_0_0_0_1px_var(--rule-strong)] hover:shadow-[inset_0_0_0_1px_var(--ink-4)]"
      }`}
    >
      <span className="block text-[14px] font-medium text-ink">{title}</span>
      <span className="mt-0.5 block text-[12.5px] leading-snug text-ink-3">{children}</span>
    </button>
  );
}

function Hint({ children }: { children: ReactNode }) {
  return <p className="rounded-lg bg-chrome px-3.5 py-3 text-[13px] leading-snug text-ink-2 shadow-[inset_0_0_0_1px_var(--rule)]">{children}</p>;
}

/** A searchable list of chapters, which folds to one line once a chapter is picked. */
function ChapterPicker({
  chapters,
  chosen,
  onPick,
  onClear,
}: {
  chapters: ChapterOverview[];
  chosen: ChapterOverview | null;
  onPick: (chapter: ChapterOverview) => void;
  onClear: () => void;
}) {
  const [query, setQuery] = useState("");
  const term = query.trim().toLowerCase();
  const shown = useMemo(
    () =>
      chapters.filter(
        (chapter) =>
          !term ||
          chapter.title.toLowerCase().includes(term) ||
          chapter.question.toLowerCase().includes(term) ||
          chapter.part.toLowerCase().includes(term) ||
          Object.values(chapter.tiers).some((info) =>
            info?.sections.some((section) => section.title.toLowerCase().includes(term)),
          ),
      ),
    [chapters, term],
  );

  if (chosen) {
    const part = splitPart(chosen.part);
    return (
      <div className="flex items-center gap-3 rounded-lg bg-raise px-3.5 py-3 shadow-[inset_0_0_0_1px_var(--rule-strong)]">
        <span className="w-6 shrink-0 text-[13px] tabular-nums text-ink-4">{chosen.index}</span>
        <span className="min-w-0 flex-1">
          <span className="block text-[14.5px] font-medium leading-snug text-ink">{chosen.title}</span>
          <span className="block truncate text-[12.5px] text-ink-3">{part.name}</span>
        </span>
        <button type="button" className="btn btn-ghost" onClick={onClear}>
          Change
        </button>
      </div>
    );
  }

  return (
    <div>
      <input
        type="search"
        autoFocus
        value={query}
        onChange={(event) => setQuery(event.target.value)}
        placeholder="Find a chapter or a topic"
        aria-label="Find a chapter or a topic"
        className="field"
      />
      <ul className="mt-2 max-h-[22rem] overflow-y-auto overscroll-contain rounded-lg border border-rule bg-raise">
        {shown.map((chapter) => (
          <li key={chapter.slug} className="border-b border-rule last:border-b-0">
            <button
              type="button"
              onClick={() => onPick(chapter)}
              className="flex w-full items-start gap-3 px-3 py-2.5 text-left hover:bg-chrome"
            >
              <span className="w-6 shrink-0 pt-0.5 text-[12.5px] tabular-nums text-ink-4">{chapter.index}</span>
              <span className="min-w-0 flex-1">
                <span className="block text-[14px] font-medium leading-snug text-ink">{chapter.title}</span>
                <span className="block truncate text-[12.5px] text-ink-3">{chapter.question || splitPart(chapter.part).name}</span>
              </span>
            </button>
          </li>
        ))}
        {shown.length === 0 && <li className="px-3 py-6 text-center text-[13px] text-ink-3">No chapter matches "{query}".</li>}
      </ul>
    </div>
  );
}

function ContentSummary({
  chapter,
  tier,
  sections,
  problems,
}: {
  chapter: ChapterOverview;
  tier: Tier;
  sections: string[] | null;
  problems: ProblemRef[] | null;
}) {
  const info = chapter.tiers[tier];
  if (!info) return null;
  const totalProblems = info.classwork + info.homework;
  if (sections === null && problems === null) {
    return <>All {plural(info.sections.length, "section")} and {plural(totalProblems, "problem")}</>;
  }
  return (
    <>
      {sections === null ? info.sections.length : sections.length} of {plural(info.sections.length, "section")},{" "}
      {problems === null ? totalProblems : problems.length} of {plural(totalProblems, "problem")}
    </>
  );
}

/** Ticks for the level's sections and problems. Everything ticked is stored as null, meaning the whole level. */
function Narrow({
  chapter,
  tier,
  sections,
  problems,
  onSections,
  onProblems,
}: {
  chapter: ChapterOverview;
  tier: Tier;
  sections: string[] | null;
  problems: ProblemRef[] | null;
  onSections: (next: string[] | null) => void;
  onProblems: (next: ProblemRef[] | null) => void;
}) {
  const info = chapter.tiers[tier];
  const body = useLoad(() => loadChapter(chapter.slug), [chapter.slug]);
  const allSections = info?.sections.map((section) => section.id) ?? [];
  const tierProblems = body.data?.tiers[tier]?.problems;
  const allProblems = tierProblems
    ? [
        ...tierProblems.classwork.map((_, i) => problemRef(tier, "classwork", i)),
        ...tierProblems.homework.map((_, i) => problemRef(tier, "homework", i)),
      ]
    : [];
  const pickedSections = sections ?? allSections;
  const pickedProblems = problems ?? allProblems;

  function toggle<T extends string>(list: T[], value: T, order: T[], commit: (next: T[] | null) => void) {
    const next = list.includes(value) ? list.filter((entry) => entry !== value) : [...list, value];
    const ordered = order.filter((entry) => next.includes(entry));
    commit(ordered.length === order.length ? null : ordered);
  }

  if (!info) return null;

  return (
    <div className="grid gap-5 sm:grid-cols-2">
      <div>
        <p className="text-[12px] font-semibold text-ink-3">
          Sections <span className="font-normal tabular-nums text-ink-4">{pickedSections.length}/{allSections.length}</span>
        </p>
        <ul className="mt-1.5 space-y-0.5">
          {info.sections.map((section, index) => (
            <li key={section.id}>
              <label className="flex min-h-9 cursor-pointer items-start gap-2.5 py-1 text-[13.5px] leading-snug text-ink-2">
                <input
                  type="checkbox"
                  checked={pickedSections.includes(section.id)}
                  onChange={() => toggle(pickedSections, section.id, allSections, onSections)}
                  className="mt-0.5 size-4 accent-[var(--accent)]"
                />
                <span className="w-6 shrink-0 tabular-nums text-ink-4">§{index + 1}</span>
                <span className="min-w-0 flex-1">
                  <Markdown variant="inline">{section.title}</Markdown>
                </span>
              </label>
            </li>
          ))}
        </ul>
      </div>
      <div>
        <p className="text-[12px] font-semibold text-ink-3">
          Problems{" "}
          <span className="font-normal tabular-nums text-ink-4">
            {tierProblems ? `${pickedProblems.length}/${allProblems.length}` : ""}
          </span>
        </p>
        {info.classwork + info.homework === 0 ? (
          <p className="mt-1.5 text-[13px] text-ink-4">This level has no problems.</p>
        ) : !tierProblems ? (
          body.error ? <ErrorLine error={body.error} /> : <p className="mt-1.5 text-[13px] text-ink-4">Loading…</p>
        ) : (
          (["classwork", "homework"] as ProblemKind[]).map((kind) =>
            tierProblems[kind].length === 0 ? null : (
              <div key={kind} className="mt-1.5">
                <p className="text-[11.5px] text-ink-4">{kind === "classwork" ? "Classwork" : "Homework"}</p>
                <ul className="space-y-0.5">
                  {tierProblems[kind].map((problem, index) => {
                    const ref = problemRef(tier, kind, index);
                    return (
                      <li key={ref}>
                        <label className="flex min-h-9 cursor-pointer items-start gap-2.5 py-1 text-[13.5px] leading-snug text-ink-2">
                          <input
                            type="checkbox"
                            checked={pickedProblems.includes(ref)}
                            onChange={() => toggle(pickedProblems, ref, allProblems, onProblems)}
                            className="mt-0.5 size-4 accent-[var(--accent)]"
                          />
                          <span className="w-6 shrink-0 tabular-nums text-ink-4">{index + 1}</span>
                          <span className="min-w-0 flex-1">
                            <Markdown variant="inline">{problem.title}</Markdown>
                          </span>
                        </label>
                      </li>
                    );
                  })}
                </ul>
              </div>
            ),
          )
        )}
      </div>
    </div>
  );
}

/** The link, big, and what to do next. */
function Done({
  lesson,
  onChange,
  onAnother,
}: {
  lesson: Lesson;
  onChange: (lesson: Lesson) => void;
  onAnother: () => void;
}) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);
  const draft = lesson.status === "draft";

  async function publish() {
    setBusy(true);
    setError(null);
    try {
      onChange(await api.updateLesson(lesson.id, { status: "planned" }));
    } catch (caught) {
      setError(caught);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div>
      <p className="text-[13px] font-medium text-good">{draft ? "Draft saved" : "Lesson created"}</p>
      <h1 className="mt-1 font-serif text-[1.9rem] font-semibold leading-tight tracking-[-0.015em] text-ink">{lesson.title}</h1>
      <p className="mt-1 text-[14px] text-ink-3">
        {TIER_LABEL[lesson.tier]} · {audienceText(lesson)}
      </p>

      <div className="mt-5">
        <ShareCard
          big
          url={lesson.share_url}
          code={lesson.share_code}
          title={lesson.title}
          hint={
            draft
              ? "Students who open the link now join it, but they see the lesson only once you publish it."
              : "Send this link to your students. When they open it, the lesson appears on their dashboard."
          }
        />
      </div>

      {draft && (
        <div className="mt-3 flex flex-wrap items-center gap-3 rounded-lg bg-chrome px-3.5 py-3 shadow-[inset_0_0_0_1px_var(--rule)]">
          <p className="min-w-0 flex-1 text-[13px] text-ink-2">This lesson is a draft, so students can't see it yet.</p>
          <button type="button" className="btn btn-primary" disabled={busy} onClick={publish}>
            {busy ? "Publishing…" : "Publish"}
          </button>
          {error ? (
            <div className="w-full">
              <ErrorLine error={error} />
            </div>
          ) : null}
        </div>
      )}

      <div className="mt-5 flex flex-wrap gap-2">
        <Link to={`/teach/lessons/${lesson.id}`} className="btn btn-secondary">
          Open lesson
        </Link>
        <Link to={`/teach/lessons/${lesson.id}/present`} className="btn btn-secondary">
          Present
        </Link>
        <button type="button" className="btn btn-ghost" onClick={onAnother}>
          Create another
        </button>
        <Link to="/dashboard" className="btn btn-ghost">
          Back to home
        </Link>
      </div>
    </div>
  );
}
