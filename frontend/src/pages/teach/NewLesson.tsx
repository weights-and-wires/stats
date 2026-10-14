/**
 * A new lesson. The teacher picks a chapter and a level, and then shapes the
 * lesson in the same two-pane editor that edits one: the chapter's outline
 * on the left, with the details, the slides, and who it's for, and a live
 * student preview on the right. Nothing is saved until **Create and
 * publish** or **Save as draft**; after that, the lesson's own page takes
 * over and every edit saves by itself.
 *
 * Other pages deep-link here with `?chapter=SLUG&tier=T&student=ID&class=ID`.
 */

import { useCallback, useMemo, useRef, useState, type ReactNode } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";

import MemberPicker from "../../components/teach/MemberPicker";
import TeachNav from "../../components/teach/TeachNav";
import DetailsPanel from "../../components/teach/editor/DetailsPanel";
import Outline, { type OutlineValue } from "../../components/teach/editor/Outline";
import PaneTabs, { type Pane } from "../../components/teach/editor/PaneTabs";
import SlidesPanel from "../../components/teach/editor/SlidesPanel";
import StudentPreview from "../../components/teach/editor/StudentPreview";
import { freshDraft, type Draft } from "../../components/teach/editor/draft";
import { LevelTag, TIER_LABEL, TierDot } from "../../components/TierSwitch";
import { ErrorLine, Failure, Field, Loading, RequireRole, loadTeachChapter, plural, useLoad } from "../../components/teach/kit";
import { audienceText } from "../../components/teach/share";
import {
  TIERS,
  api,
  teachApi,
  type Chapter,
  type ChapterOverview,
  type ClassSummary,
  type NewLessonFull,
  type StudentSummary,
  type Tier,
} from "../../lib/api";
import { splitPart } from "../../lib/parts";

type Who = "students" | "class" | "link";

export default function NewLesson() {
  return (
    <RequireRole role="teacher">
      <Start />
    </RequireRole>
  );
}

function defaultTier(chapter: ChapterOverview, ...wanted: (Tier | null | undefined)[]): Tier {
  for (const tier of [...wanted, "undergrad" as Tier]) {
    if (tier && chapter.tiers[tier]) return tier;
  }
  return TIERS.find((tier) => chapter.tiers[tier]) ?? "undergrad";
}

function tierFacts(chapter: ChapterOverview, tier: Tier): string {
  const info = chapter.tiers[tier];
  if (!info) return chapter.dedicated ? "Not at this level" : "Not written";
  return [
    info.minutes ? `${info.minutes} min` : null,
    plural(info.sections.length, "section"),
    info.deep_sections.length ? `${info.deep_sections.length} deep` : null,
    plural(info.classwork + info.homework, "problem"),
    info.practice ? `${info.practice} practice` : null,
    info.slides ? plural(info.slides, "student slide") : null,
    info.teacher_slides ? plural(info.teacher_slides, "teacher slide") : null,
  ]
    .filter(Boolean)
    .join(" · ");
}

function Start() {
  const overview = useLoad(() => api.overview(), []);
  // A failure to load the students or classes shouldn't block making a
  // lesson for anyone with the link, so both fall back to empty lists.
  const students = useLoad(() => api.students().catch(() => [] as StudentSummary[]), []);
  const classes = useLoad(() => api.classes().catch(() => [] as ClassSummary[]), []);
  const [params] = useSearchParams();
  const wantTier = params.get("tier");
  const paramTier = (TIERS as readonly string[]).includes(wantTier ?? "") ? (wantTier as Tier) : null;
  const paramClass = Number(params.get("class")) || null;
  const [picked, setPicked] = useState<{ slug: string; tier: Tier } | null>(null);

  if (overview.error && !overview.data) return <Failure error={overview.error} onRetry={overview.reload} />;
  if (!overview.data || !students.data || !classes.data) return <Loading label="Getting the chapters ready…" />;

  const chapters = overview.data.chapters;
  const initialClass = classes.data.find((entry) => entry.id === paramClass) ?? null;
  const fromLink = chapters.find((chapter) => chapter.slug === params.get("chapter")) ?? null;
  const choice =
    picked ?? (fromLink ? { slug: fromLink.slug, tier: defaultTier(fromLink, paramTier, initialClass?.default_tier) } : null);

  return (
    <div className="min-h-0 flex-1 overflow-y-auto overscroll-contain">
      <div className={`mx-auto px-4 pb-16 pt-6 sm:px-6 lg:pt-8 ${choice ? "max-w-[88rem]" : "max-w-3xl"}`}>
        <TeachNav />
        {choice ? (
          <Compose
            key={`${choice.slug}-${choice.tier}`}
            overview={chapters.find((chapter) => chapter.slug === choice.slug)!}
            tier={choice.tier}
            students={students.data}
            classes={classes.data}
            onChangeChapter={() => setPicked(null)}
            onReset={setPicked}
          />
        ) : (
          <Picker chapters={chapters} preferred={paramTier ?? initialClass?.default_tier ?? null} onPick={setPicked} />
        )}
      </div>
    </div>
  );
}

/** The first step: a chapter and a level, with what each level holds. */
function Picker({
  chapters,
  preferred,
  onPick,
}: {
  chapters: ChapterOverview[];
  preferred: Tier | null;
  onPick: (choice: { slug: string; tier: Tier }) => void;
}) {
  const [chosen, setChosen] = useState<ChapterOverview | null>(null);
  return (
    <div>
      <h1 className="font-serif text-[1.9rem] font-semibold leading-tight tracking-[-0.015em] text-ink">New lesson</h1>
      <p className="mt-1 text-[14px] leading-snug text-ink-3">
        Pick a chapter and a level. Then choose what it teaches, with a live preview of what students see.
      </p>
      <div className="mt-6">
        <ChapterPicker chapters={chapters} chosen={chosen} onPick={setChosen} onClear={() => setChosen(null)} />
      </div>
      {chosen && (
        <div className="mt-4">
          <p className="text-[12.5px] font-medium text-ink-3">Level</p>
          <div role="group" aria-label="Level" className="mt-1.5 grid gap-2 sm:grid-cols-2">
            {TIERS.map((tier) => {
              const written = !!chosen.tiers[tier];
              return (
                <button
                  key={tier}
                  type="button"
                  disabled={!written}
                  onClick={() => onPick({ slug: chosen.slug, tier })}
                  className="rounded-lg bg-raise px-3.5 py-3 text-left shadow-[inset_0_0_0_1px_var(--rule-strong)] transition-shadow hover:shadow-[inset_0_0_0_2px_var(--ink)] disabled:opacity-40"
                >
                  <span className="flex items-center gap-1.5 text-[14px] font-medium text-ink">
                    <TierDot tier={tier} />
                    {TIER_LABEL[tier]}
                    {tier === preferred && <span className="text-[12px] font-normal text-ink-4">· the class's level</span>}
                  </span>
                  <span className="mt-0.5 block text-[12.5px] leading-snug text-ink-3">{tierFacts(chosen, tier)}</span>
                </button>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}

function Compose({
  overview,
  tier,
  students,
  classes,
  onChangeChapter,
  onReset,
}: {
  overview: ChapterOverview;
  tier: Tier;
  students: StudentSummary[];
  classes: ClassSummary[];
  onChangeChapter: () => void;
  onReset: (choice: { slug: string; tier: Tier }) => void;
}) {
  const chapter = useLoad(() => loadTeachChapter(overview.slug), [overview.slug]);
  if (chapter.error && !chapter.data) return <Failure error={chapter.error} onRetry={chapter.reload} />;
  if (!chapter.data) return <Loading label="Loading the chapter…" />;
  return (
    <Composer
      chapter={chapter.data}
      overview={overview}
      tier={tier}
      students={students}
      classes={classes}
      onChangeChapter={onChangeChapter}
      onReset={onReset}
    />
  );
}

function Composer({
  chapter,
  overview,
  tier,
  students,
  classes,
  onChangeChapter,
}: {
  chapter: Chapter;
  overview: ChapterOverview;
  tier: Tier;
  students: StudentSummary[];
  classes: ClassSummary[];
  onChangeChapter: () => void;
  onReset: (choice: { slug: string; tier: Tier }) => void;
}) {
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const paramStudent = Number(params.get("student")) || null;
  const paramClass = Number(params.get("class")) || null;
  const initialClass = classes.find((entry) => entry.id === paramClass) ?? null;

  const [draft, setDraft] = useState<Draft>(() => freshDraft(chapter.title, tier, overview.tiers[tier]?.minutes ?? null));
  const [pane, setPane] = useState<Pane>("content");
  const [mobile, setMobile] = useState<"edit" | "preview">("edit");
  const [who, setWho] = useState<Who>(initialClass ? "class" : paramStudent || students.length > 0 ? "students" : "link");
  const [memberIds, setMemberIds] = useState<number[]>(
    paramStudent && students.some((student) => student.id === paramStudent) ? [paramStudent] : [],
  );
  const [classId, setClassId] = useState<number | null>(initialClass?.id ?? classes[0]?.id ?? null);
  const [busy, setBusy] = useState<"planned" | "draft" | null>(null);
  const [error, setError] = useState<unknown>(null);
  const preview = useRef<HTMLDivElement>(null);
  const chosenClass = classes.find((entry) => entry.id === classId) ?? null;

  const change = useCallback((patch: Partial<Draft>) => setDraft((current) => ({ ...current, ...patch })), []);
  const focus = useCallback((id: string) => {
    setMobile("preview");
    const kind = id.split(":")[1];
    window.requestAnimationFrame(() => {
      preview.current?.querySelector(kind ? `#${kind}` : `[id="${id}"]`)?.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  }, []);

  const needsMembers = who === "students" && students.length > 0 && memberIds.length === 0;
  const needsClass = who === "class" && !chosenClass;
  const ready = !!chapter.tiers[draft.tier] && !needsMembers && !needsClass;

  async function create(status: "planned" | "draft") {
    if (!ready) return;
    setBusy(status);
    setError(null);
    const body: NewLessonFull = {
      chapter_slug: chapter.slug,
      tier: draft.tier,
      title: draft.title.trim() || chapter.title,
      status,
      scheduled_on: draft.scheduled_on,
      due_on: draft.due_on,
      duration_minutes: draft.duration_minutes,
      objectives: draft.objectives,
      student_notes: draft.student_notes.trim(),
      teacher_notes: draft.teacher_notes,
      sections: draft.sections,
      problems: draft.problems,
      practice: draft.practice,
      practice_visible: draft.practice_visible,
      practice_more: draft.practice_more,
      hidden_slides: draft.hidden_slides,
      extra_slides: draft.extra_slides,
      ...(who === "class"
        ? { class_id: chosenClass!.id, audience: "class" as const }
        : { class_id: null, audience: "selected" as const, member_ids: who === "students" ? memberIds : [] }),
    };
    try {
      const made = await teachApi.create(body);
      navigate(`/teach/lessons/${made.id}?created=1`, { replace: true });
    } catch (caught) {
      setError(caught);
      setBusy(null);
    }
  }

  const outlineValue: OutlineValue = {
    sections: draft.sections,
    problems: draft.problems,
    practice: draft.practice,
    hidden_slides: draft.hidden_slides,
    practice_visible: draft.practice_visible,
    practice_more: draft.practice_more,
  };
  const whoText =
    who === "class"
      ? chosenClass
        ? `Everyone in ${chosenClass.name}`
        : "Pick a class"
      : who === "students" && memberIds.length > 0
        ? audienceText({ audience: "selected", class_name: null, members: students.filter((student) => memberIds.includes(student.id)) })
        : "Anyone with the link";

  return (
    <div>
      <nav aria-label="Breadcrumb" className="text-[13px] text-ink-3">
        <Link to="/teach" className="hover:text-ink">
          Lessons
        </Link>
        <span className="mx-1.5 text-ink-4">/</span>
        <span className="text-ink-2">New lesson</span>
      </nav>
      <header className="mt-2 flex flex-wrap items-start gap-3">
        <div className="min-w-0 flex-[1_1_18rem]">
          <h1 className="font-serif text-[1.75rem] font-semibold leading-tight tracking-[-0.015em] text-ink">{draft.title || chapter.title}</h1>
          <p className="mt-1.5 flex flex-wrap items-center gap-x-2 gap-y-1 text-[12.5px] text-ink-3">
            <span className="rounded-full px-2 py-0.5 text-[11.5px] font-medium text-ink-3 shadow-[inset_0_0_0_1px_var(--rule-strong)]">New</span>
            <span>{chapter.title}</span>
            <button type="button" onClick={onChangeChapter} className="text-accent hover:underline">
              Change chapter
            </button>
            <span className="text-ink-4">·</span>
            <span className="inline-flex items-center gap-1.5">
              <TierDot tier={draft.tier} />
              {TIER_LABEL[draft.tier]}
            </span>
            <span className="text-ink-4">·</span>
            <span>{whoText}</span>
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <button type="button" className="btn btn-primary" disabled={!ready || busy !== null} onClick={() => void create("planned")}>
            {busy === "planned" ? "Creating…" : "Create and publish"}
          </button>
          <button type="button" className="btn btn-secondary" disabled={!ready || busy !== null} onClick={() => void create("draft")}>
            {busy === "draft" ? "Saving…" : "Save as draft"}
          </button>
        </div>
      </header>
      <div className="mt-2">
        <ErrorLine error={error} />
        {!ready && (
          <p className="text-[12.5px] text-ink-3">
            {needsClass ? "Pick a class under Who it's for." : needsMembers ? "Pick at least one student under Who it's for, or choose Anyone with the link." : ""}
          </p>
        )}
      </div>

      <div className="mt-3 flex gap-1 rounded-lg bg-chrome p-[3px] shadow-[inset_0_0_0_1px_var(--rule)] lg:hidden" role="tablist" aria-label="Edit or preview">
        {(["edit", "preview"] as const).map((option) => (
          <button
            key={option}
            type="button"
            role="tab"
            aria-selected={mobile === option}
            onClick={() => setMobile(option)}
            className={`min-h-9 flex-1 rounded-md text-[13px] font-medium ${mobile === option ? "bg-raise text-ink shadow-[inset_0_0_0_1px_var(--rule-strong)]" : "text-ink-3"}`}
          >
            {option === "edit" ? "Edit" : "Student preview"}
          </button>
        ))}
      </div>

      <div className="mt-4 lg:grid lg:grid-cols-[minmax(22rem,30rem)_minmax(0,1fr)] lg:gap-6">
        <aside
          aria-label="Shape the lesson"
          className={`${mobile === "edit" ? "block" : "hidden"} lg:sticky lg:top-3 lg:block lg:max-h-[calc(100dvh-4.5rem)] lg:self-start lg:overflow-y-auto lg:overscroll-contain lg:pr-1`}
        >
          <PaneTabs
            value={pane}
            onChange={setPane}
            panes={[
              { id: "content", label: "Content" },
              { id: "students", label: "Who it's for" },
              { id: "details", label: "Details" },
              { id: "slides", label: "Slides" },
            ]}
          />
          <div className="mt-3 pb-4">
            {pane === "content" && <Outline chapter={chapter} tier={draft.tier} value={outlineValue} onChange={change} onFocus={focus} />}
            {pane === "details" && <DetailsPanel chapter={chapter} draft={draft} onChange={change} placeholderTitle={chapter.title} showStatus={false} />}
            {pane === "slides" && <SlidesPanel chapter={chapter} draft={draft} onChange={change} />}
            {pane === "students" && (
              <WhoPanel
                who={who}
                setWho={setWho}
                students={students}
                classes={classes}
                memberIds={memberIds}
                setMemberIds={setMemberIds}
                classId={classId}
                setClassId={setClassId}
                needsMembers={needsMembers}
              />
            )}
          </div>
        </aside>

        <section aria-label="Student preview" className={`${mobile === "preview" ? "block" : "hidden"} min-w-0 lg:block`}>
          <div className="rounded-xl bg-raise shadow-[inset_0_0_0_1px_var(--rule-strong)]">
            <p className="border-b border-rule px-4 py-2.5 text-[12.5px] font-medium text-ink-3">Student preview · updates as you edit</p>
            <div className="mx-auto max-w-[44rem] px-5 py-6 sm:px-8">
              <StudentPreview ref={preview} chapter={chapter} draft={draft} context={who === "class" && chosenClass ? chosenClass.name : "Your lesson"} />
            </div>
          </div>
        </section>
      </div>
    </div>
  );
}

function WhoPanel({
  who,
  setWho,
  students,
  classes,
  memberIds,
  setMemberIds,
  classId,
  setClassId,
  needsMembers,
}: {
  who: Who;
  setWho: (who: Who) => void;
  students: StudentSummary[];
  classes: ClassSummary[];
  memberIds: number[];
  setMemberIds: (ids: number[]) => void;
  classId: number | null;
  setClassId: (id: number) => void;
  needsMembers: boolean;
}) {
  return (
    <div>
      <div role="radiogroup" aria-label="Who it's for" className="grid gap-2">
        <Choice on={who === "class"} onClick={() => setWho("class")} title="A class">
          Everyone in the class, now and later.
        </Choice>
        <Choice on={who === "students"} onClick={() => setWho("students")} title="Specific students">
          Only the students you pick, plus anyone who opens the link.
        </Choice>
        <Choice on={who === "link"} onClick={() => setWho("link")} title="Anyone with the link">
          Nobody is added. Whoever opens the link joins.
        </Choice>
      </div>
      <div className="mt-3">
        {who === "students" &&
          (students.length === 0 ? (
            <Hint>
              You don't have any students yet. Create the lesson and send the link: anyone who opens it can join, and they appear in your
              students list.
            </Hint>
          ) : (
            <>
              <MemberPicker students={students} selected={memberIds} onChange={setMemberIds} />
              {needsMembers && <p className="mt-2 text-[12.5px] text-ink-3">Pick at least one student, or choose Anyone with the link.</p>}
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
              <select id="new-lesson-class" value={classId ?? ""} onChange={(event) => setClassId(Number(event.target.value))} className="field py-1.5!">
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
      <p className="mt-4 text-[12px] leading-snug text-ink-4">
        Tailoring for each student, such as a different level or extra problems, opens on the lesson's page once it exists.
      </p>
    </div>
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
  // A title match ranks first, then the chapter's question or part, then a
  // section title. Chapters keep book order within each rank.
  const shown = useMemo(() => {
    if (!term) return chapters;
    const rank = (chapter: ChapterOverview): number => {
      if (chapter.title.toLowerCase().includes(term)) return 0;
      if (chapter.question.toLowerCase().includes(term) || chapter.part.toLowerCase().includes(term)) return 1;
      const inSections = Object.values(chapter.tiers).some((info) =>
        info?.sections.some((section) => section.title.toLowerCase().includes(term)),
      );
      return inSections ? 2 : -1;
    };
    return chapters
      .map((chapter) => ({ chapter, rank: rank(chapter) }))
      .filter((entry) => entry.rank >= 0)
      .sort((a, b) => a.rank - b.rank)
      .map((entry) => entry.chapter);
  }, [chapters, term]);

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
                <span className="block text-[14px] font-medium leading-snug text-ink">
                  {chapter.title}
                  {chapter.dedicated && <LevelTag levels={chapter.levels} className="ml-2 align-[1px]" />}
                </span>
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

