/**
 * The teaching book: the whole book seen through one class.
 *
 * `/teach/book` lists every chapter with what the class has of it, and how
 * much of the book that covers. `/teach/book/:slug` opens one chapter, with
 * every core section, deep section, slide, and pool problem beside
 * a switch that includes it or leaves it out. `?class=ID` picks the class,
 * and `?class=none` looks at the teacher's standalone lessons instead.
 *
 * What's picked for a class and chapter is stored as that class's lesson
 * for the chapter, so progress tracking keeps working. The first pick
 * creates the lesson as a draft; publishing it is a separate, explicit step.
 * A chapter with several lessons asks which one is being edited.
 */

import { useCallback, useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import { Link, useNavigate, useParams, useSearchParams } from "react-router-dom";

import Markdown from "../../../components/Markdown";
import { LevelTag, TIER_LABEL, TierDot } from "../../../components/TierSwitch";
import TeachNav from "../../../components/teach/TeachNav";
import { NO_FILTER, ProblemChips, ProblemFilterBar, filterActive, matches, type ProblemFilter } from "../../../components/teach/ProblemChips";
import SlideSetSwitch, { useSlideSet } from "../../../components/SlideSetSwitch";
import { SlideThumb } from "../../../components/teach/editor/Outline";
import {
  chosenPractice,
  chosenProblems,
  chosenSections,
  counts,
  followTier,
  normalPractice,
  normalProblems,
  normalSections,
  slideShown,
  tierParts,
  togglePractice,
  toggleProblem,
  toggleSection,
  toggleSlide,
  type Selection,
} from "../../../components/teach/editor/draft";
import {
  Chevron,
  ConfirmButton,
  Empty,
  ErrorLine,
  Failure,
  Loading,
  ProgressBar,
  RequireRole,
  StatusChip,
  TierTag,
  formatDate,
  loadTeachChapter,
  plural,
  useLoad,
} from "../../../components/teach/kit";
import {
  TIERS,
  nearestTier,
  api,
  teachApi,
  tierSlides,
  type Chapter,
  type ChapterOverview,
  type ClassSummary,
  type Slide,
  type LessonFields,
  type Overview,
  type Problem,
  type ProblemRef,
  type TeachLesson,
  type TeachingBook,
  type Tier,
} from "../../../lib/api";
import { resolveRef } from "../../../lib/lessons";
import { KIND_LABEL, type Section } from "../../../lib/outline";
import { splitPart } from "../../../lib/parts";

const CLASS_KEY = "stats.teachbook.class";
const VIEW_KEY = "stats.teachbook.view";

type Lens = number | null;
type Scope = "all" | "selected";

function remembered(key: string): string | null {
  try {
    return window.localStorage.getItem(key);
  } catch {
    return null;
  }
}

function remember(key: string, value: string) {
  try {
    window.localStorage.setItem(key, value);
  } catch {
    // Without storage the choice lasts as long as the page.
  }
}

export default function TeachBook() {
  return (
    <RequireRole role="teacher">
      <Book />
    </RequireRole>
  );
}

function Book() {
  const { slug } = useParams();
  const [params, setParams] = useSearchParams();
  const classes = useLoad(() => api.classes(), []);
  const overview = useLoad(() => api.overview(), []);

  // The class in the address wins, then the last one used, then the first.
  const raw = params.get("class") ?? remembered(CLASS_KEY);
  const known = classes.data ?? [];
  const lens: Lens | undefined = !classes.data
    ? undefined
    : raw === "none"
      ? null
      : known.some((entry) => String(entry.id) === raw)
        ? Number(raw)
        : (known[0]?.id ?? null);

  const [scope, setScopeState] = useState<Scope>(() => (remembered(VIEW_KEY) === "selected" ? "selected" : "all"));
  const setScope = (next: Scope) => {
    setScopeState(next);
    remember(VIEW_KEY, next);
  };

  const pickLens = (next: Lens) => {
    const value = next === null ? "none" : String(next);
    remember(CLASS_KEY, value);
    const out = new URLSearchParams(params);
    out.set("class", value);
    out.delete("lesson");
    setParams(out, { replace: true });
  };

  const book = useLoad(() => (lens === undefined ? Promise.resolve(null) : teachApi.book(lens)), [lens]);

  if (classes.error && !classes.data) return <Failure error={classes.error} onRetry={classes.reload} />;
  if (overview.error && !overview.data) return <Failure error={overview.error} onRetry={overview.reload} />;
  if (book.error && !book.data) return <Failure error={book.error} onRetry={book.reload} />;
  if (lens === undefined || !overview.data || !book.data) return <Loading label="Opening the teaching book…" />;

  const bar = <LensBar classes={known} lens={lens} onLens={pickLens} scope={scope} onScope={setScope} />;

  return (
    <div className="min-h-0 flex-1 overflow-y-auto overscroll-contain">
      <div className="mx-auto max-w-5xl px-4 pb-20 pt-6 sm:px-8 lg:pt-8">
        <TeachNav />
        {slug ? (
          <ChapterView
            key={`${slug}-${lens}`}
            slug={slug}
            lens={lens}
            book={book.data}
            overview={overview.data}
            scope={scope}
            bar={bar}
            onBookChange={book.reload}
            setBook={book.setData as (update: (current: TeachingBook) => TeachingBook) => void}
          />
        ) : (
          <BookIndex lens={lens} book={book.data} overview={overview.data} scope={scope} bar={bar} onBookChange={book.reload} />
        )}
      </div>
    </div>
  );
}

function lensQuery(lens: Lens): string {
  return `?class=${lens === null ? "none" : lens}`;
}

/** The class picker and the whole-or-selected switch, at the top of both views. */
function LensBar({
  classes,
  lens,
  onLens,
  scope,
  onScope,
}: {
  classes: ClassSummary[];
  lens: Lens;
  onLens: (lens: Lens) => void;
  scope: Scope;
  onScope: (scope: Scope) => void;
}) {
  return (
    <div className="flex flex-wrap items-center gap-2">
      <label className="flex min-w-0 items-center gap-2 text-[13px] text-ink-3">
        <span className="shrink-0">Teaching</span>
        <select
          value={lens === null ? "none" : String(lens)}
          onChange={(event) => onLens(event.target.value === "none" ? null : Number(event.target.value))}
          className="field w-auto! min-w-0 max-w-64 py-1.5! font-medium text-ink!"
          aria-label="Class"
        >
          {classes.map((entry) => (
            <option key={entry.id} value={entry.id}>
              {entry.name} ({plural(entry.students, "student")})
            </option>
          ))}
          <option value="none">No class: standalone lessons</option>
        </select>
      </label>
      <span className="flex-1" />
      <div role="radiogroup" aria-label="What to show" className="inline-flex gap-0.5 rounded-lg bg-chrome p-[3px] shadow-[inset_0_0_0_1px_var(--rule)]">
        {(
          [
            ["all", "Whole book"],
            ["selected", "Only selected"],
          ] as const
        ).map(([value, label]) => (
          <button
            key={value}
            type="button"
            role="radio"
            aria-checked={scope === value}
            onClick={() => onScope(value)}
            className={`min-h-8 rounded-md px-3 text-[13px] font-medium transition-colors ${
              scope === value ? "bg-raise text-ink shadow-[inset_0_0_0_1px_var(--rule-strong)]" : "text-ink-3 hover:text-ink"
            }`}
          >
            {label}
          </button>
        ))}
      </div>
    </div>
  );
}

/* ------------------------------------------------------------------------
   The whole book.
   ------------------------------------------------------------------------ */

/** What a lesson holds of its tier, in words, from the overview's counts. */
function lessonFacts(lesson: TeachLesson, info: ChapterOverview["tiers"][Tier]): string {
  if (!info) return "";
  const sections = lesson.sections;
  const core = sections === null ? info.sections.length : sections.filter((id) => id.startsWith("s-")).length;
  const deep = sections === null ? 0 : sections.filter((id) => id.startsWith("d-")).length;
  const problems = lesson.problems === null ? info.classwork + info.homework : lesson.problems.length;
  const practice = lesson.practice === null ? info.practice : lesson.practice.length;
  // Count each set's slides against its own hidden ids: `lecture:` ids hide
  // student slides and `deck:` ids teacher slides.
  const hidden = (prefix: string) => lesson.hidden_slides.filter((id) => id.startsWith(prefix)).length;
  const slides = Math.max(0, info.slides - hidden("lecture:"));
  const teacherSlides = Math.max(0, info.teacher_slides - hidden("deck:"));
  return [
    `${core}/${info.sections.length} sections`,
    deep ? `${deep} deep` : null,
    plural(problems, "problem"),
    practice ? `${practice} practice` : null,
    info.slides ? plural(slides, "student slide") : null,
    info.teacher_slides ? plural(teacherSlides, "teacher slide") : null,
  ]
    .filter(Boolean)
    .join(" · ");
}

function BookIndex({
  lens,
  book,
  overview,
  scope,
  bar,
  onBookChange,
}: {
  lens: Lens;
  book: TeachingBook;
  overview: Overview;
  scope: Scope;
  bar: ReactNode;
  onBookChange: () => void;
}) {
  const [busy, setBusy] = useState<string | null>(null);
  const [error, setError] = useState<unknown>(null);
  const info = new Map(overview.chapters.map((chapter) => [chapter.slug, chapter]));
  const drafts = book.chapters.flatMap((chapter) => chapter.lessons.filter((lesson) => lesson.status === "draft"));
  const parts = useMemo(() => {
    const out: { part: string; chapters: TeachingBook["chapters"] }[] = [];
    for (const chapter of book.chapters) {
      const last = out[out.length - 1];
      if (last && last.part === chapter.part) last.chapters.push(chapter);
      else out.push({ part: chapter.part, chapters: [chapter] });
    }
    return out;
  }, [book.chapters]);

  async function include(slug: string) {
    setBusy(slug);
    setError(null);
    try {
      await createLesson(lens, slug, book.class?.default_tier ?? null, {});
      onBookChange();
    } catch (caught) {
      setError(caught);
    } finally {
      setBusy(null);
    }
  }

  async function publishAll() {
    setBusy("publish");
    setError(null);
    try {
      for (const lesson of drafts) await teachApi.update(lesson.id, { status: "planned" });
      onBookChange();
    } catch (caught) {
      setError(caught);
    } finally {
      setBusy(null);
    }
  }

  const cov = book.coverage;
  const who = book.class ? book.class.name : "your standalone lessons";

  return (
    <div>
      <header>
        <h1 className="font-serif text-[1.9rem] font-semibold leading-tight tracking-[-0.015em] text-ink">Teaching book</h1>
        <p className="mt-1 max-w-[42rem] text-[14px] leading-snug text-ink-3">
          The whole book through {book.class ? "one class" : "your standalone lessons"}. Include a chapter, then open it to pick its
          sections, slides, and problems. What you pick is saved as the class's lesson for that chapter.
        </p>
      </header>
      <div className="mt-5">{bar}</div>

      <section aria-label="Coverage" className="mt-5 grid gap-4 rounded-xl bg-raise p-4 shadow-[inset_0_0_0_1px_var(--rule-strong)] sm:grid-cols-[auto_1fr] sm:items-center sm:p-5">
        <div className="flex items-baseline gap-2">
          <span className="font-serif text-[2.6rem] font-semibold leading-none tabular-nums text-ink">{Math.round(cov.share * 100)}%</span>
          <span className="text-[13px] text-ink-3">of the book&apos;s core text</span>
        </div>
        <div className="min-w-0">
          <p className="text-[13.5px] text-ink-2">
            <span className="font-medium text-ink">{who}</span> has {cov.included} of {plural(cov.chapters, "chapter")}
            {cov.included > 0 && `, ${cov.published} published`}
            {drafts.length > 0 && `, ${plural(drafts.length, "draft")}`}.
          </p>
          <div className="mt-2 flex gap-[3px]" aria-hidden>
            {book.chapters.map((chapter) => (
              <span
                key={chapter.slug}
                title={`${chapter.index}. ${chapter.title}`}
                className="h-2 flex-1 rounded-full"
                style={{
                  background: chapter.lessons.length
                    ? chapter.coverage.published
                      ? `color-mix(in oklab, var(--good) ${35 + 65 * chapter.coverage.share}%, var(--sunk))`
                      : `color-mix(in oklab, var(--warn) ${30 + 50 * chapter.coverage.share}%, var(--sunk))`
                    : "color-mix(in oklab, var(--ink) 12%, transparent)",
                }}
              />
            ))}
          </div>
          <p className="mt-1.5 flex flex-wrap gap-x-3 text-[11.5px] text-ink-4">
            <span className="inline-flex items-center gap-1">
              <span className="size-2 rounded-full bg-good" /> Published
            </span>
            <span className="inline-flex items-center gap-1">
              <span className="size-2 rounded-full bg-warn" /> Draft
            </span>
            <span className="inline-flex items-center gap-1">
              <span className="size-2 rounded-full bg-[color-mix(in_oklab,var(--ink)_12%,transparent)]" /> Not included
            </span>
          </p>
        </div>
        {drafts.length > 0 && (
          <div className="flex flex-wrap items-center gap-2 border-t border-rule pt-3 sm:col-span-2">
            <p className="min-w-0 flex-1 text-[13px] text-ink-3">Drafts stay hidden from students until you publish them.</p>
            <ConfirmButton
              label={`Publish ${plural(drafts.length, "draft")}`}
              confirm={`Publish all ${drafts.length}?`}
              onConfirm={() => void publishAll()}
              busy={busy === "publish"}
              className="btn btn-secondary"
            />
          </div>
        )}
      </section>
      <div className="mt-2">
        <ErrorLine error={error} />
      </div>

      {parts.map(({ part, chapters }) => {
        const shown = scope === "selected" ? chapters.filter((chapter) => chapter.lessons.length > 0) : chapters;
        if (shown.length === 0) return null;
        const { number: label, name } = splitPart(part);
        const included = chapters.filter((chapter) => chapter.lessons.length > 0).length;
        return (
          <section key={part} className="mt-8">
            <div className="flex items-baseline gap-3 border-b border-rule-strong pb-1.5">
              <h2 className="min-w-0 flex-1 text-[13px] font-semibold text-ink">
                {label && <span className="text-ink-4">Part {label} · </span>}
                {name}
              </h2>
              <span className="text-[12px] tabular-nums text-ink-4">
                {included}/{chapters.length}
              </span>
            </div>
            <ol>
              {shown.map((chapter) => {
                const lesson = chapter.lessons[0];
                const facts = lesson ? lessonFacts(lesson, info.get(chapter.slug)?.tiers[lesson.tier]) : "";
                return (
                  <li key={chapter.slug} className="border-b border-rule">
                    <div className="flex flex-wrap items-center gap-x-3 gap-y-1.5 py-3">
                      <span className="w-6 shrink-0 text-right text-[13px] tabular-nums text-ink-4">{chapter.index}</span>
                      <Link to={`/teach/book/${chapter.slug}${lensQuery(lens)}`} className="group min-w-0 flex-[1_1_14rem]">
                        <span className="block text-[14.5px] font-medium leading-snug text-ink group-hover:text-accent">
                          {chapter.title}
                          {chapter.dedicated && <LevelTag levels={chapter.levels} className="ml-2 align-[1px]" />}
                        </span>
                        <span className="mt-0.5 block text-[12.5px] leading-snug text-ink-3">
                          {lesson ? (
                            <span className="inline-flex flex-wrap items-center gap-x-2 gap-y-0.5">
                              <TierTag tier={lesson.tier} />
                              <span>{facts}</span>
                              {chapter.lessons.length > 1 && <span className="text-ink-4">· {plural(chapter.lessons.length, "lesson")}</span>}
                              {lesson.scheduled_on && <span className="text-ink-4">· {formatDate(lesson.scheduled_on)}</span>}
                            </span>
                          ) : (
                            info.get(chapter.slug)?.question
                          )}
                        </span>
                      </Link>
                      <div className="ml-9 flex shrink-0 items-center gap-2 sm:ml-0">
                        {lesson ? (
                          <>
                            <span className="hidden w-24 sm:block" title={`${Math.round(chapter.coverage.share * 100)}% of the core sections`}>
                              <ProgressBar percent={chapter.coverage.share * 100} bare state={chapter.coverage.published ? "completed" : "in_progress"} />
                            </span>
                            <StatusChip status={chapter.lessons.some((l) => l.status !== "draft") ? (chapter.lessons.find((l) => l.status !== "draft")!.status) : "draft"} />
                            <Link to={`/teach/book/${chapter.slug}${lensQuery(lens)}`} className="btn btn-ghost min-h-8!">
                              Open
                            </Link>
                          </>
                        ) : (
                          <>
                            <span className="text-[12px] text-ink-4">Not included</span>
                            <button type="button" className="btn btn-secondary min-h-8!" disabled={busy !== null} onClick={() => void include(chapter.slug)}>
                              {busy === chapter.slug ? "Including…" : "Include"}
                            </button>
                          </>
                        )}
                      </div>
                    </div>
                  </li>
                );
              })}
            </ol>
          </section>
        );
      })}
      {scope === "selected" && cov.included === 0 && (
        <div className="mt-8">
          <Empty title="Nothing selected yet">Switch to Whole book, and include a chapter to start.</Empty>
        </div>
      )}
    </div>
  );
}

/** A new draft lesson for a chapter, in the class or standalone, with some picks already made. */
function createLesson(lens: Lens, slug: string, tier: Tier | null, fields: LessonFields): Promise<TeachLesson> {
  const body = { chapter_slug: slug, ...(tier ? { tier } : {}), ...fields, status: "draft" as const };
  return lens === null ? teachApi.create({ ...body, class_id: null, audience: "selected" }) : teachApi.addToClass(lens, body);
}

/* ------------------------------------------------------------------------
   One chapter.
   ------------------------------------------------------------------------ */

type Picks = Selection & { tier: Tier; practice_visible: number; practice_more: boolean };

function picksOf(lesson: TeachLesson): Picks {
  return {
    tier: lesson.tier,
    sections: lesson.sections,
    problems: lesson.problems,
    practice: lesson.practice,
    hidden_slides: lesson.hidden_slides,
    practice_visible: lesson.practice_visible,
    practice_more: lesson.practice_more,
  };
}

function ChapterView({
  slug,
  lens,
  book,
  overview,
  scope,
  bar,
  onBookChange,
  setBook,
}: {
  slug: string;
  lens: Lens;
  book: TeachingBook;
  overview: Overview;
  scope: Scope;
  bar: ReactNode;
  onBookChange: () => void;
  setBook: (update: (current: TeachingBook) => TeachingBook) => void;
}) {
  const chapter = useLoad(() => loadTeachChapter(slug), [slug]);
  const entry = book.chapters.find((c) => c.slug === slug);
  if (chapter.error && !chapter.data) return <Failure error={chapter.error} onRetry={chapter.reload} />;
  if (!entry) return <Empty title="That chapter isn't in the book">Go back to the teaching book and pick another.</Empty>;
  if (!chapter.data) return <Loading label="Opening the chapter…" />;
  return (
    <ChapterBody
      chapter={chapter.data}
      entry={entry}
      lens={lens}
      book={book}
      overview={overview}
      scope={scope}
      bar={bar}
      onBookChange={onBookChange}
      setBook={setBook}
    />
  );
}

function ChapterBody({
  chapter,
  entry,
  lens,
  book,
  overview,
  scope,
  bar,
  onBookChange,
  setBook,
}: {
  chapter: Chapter;
  entry: TeachingBook["chapters"][number];
  lens: Lens;
  book: TeachingBook;
  overview: Overview;
  scope: Scope;
  bar: ReactNode;
  onBookChange: () => void;
  setBook: (update: (current: TeachingBook) => TeachingBook) => void;
}) {
  const navigate = useNavigate();
  const [params, setParams] = useSearchParams();
  const lessons = entry.lessons;
  const wanted = Number(params.get("lesson"));
  const lesson = lessons.find((l) => l.id === wanted) ?? lessons[0] ?? null;

  const classTier = book.class?.default_tier ?? null;
  // The class's level, or undergraduate, or the nearest level a dedicated topic has.
  const firstTier = nearestTier(chapter.available, classTier ?? "undergrad");
  // Picks as the teacher last made them, ahead of the server while a save is on its way.
  const [picks, setPicks] = useState<Picks | null>(() => (lesson ? picksOf(lesson) : null));
  const [viewTier, setViewTier] = useState<Tier>(lesson?.tier ?? firstTier);
  const [saving, setSaving] = useState(0);
  const [error, setError] = useState<unknown>(null);
  const [creating, setCreating] = useState(false);
  const queue = useRef<Promise<unknown>>(Promise.resolve());
  const lessonId = lesson?.id ?? null;

  useEffect(() => {
    setPicks(lesson ? picksOf(lesson) : null);
    if (lesson) setViewTier(lesson.tier);
    // Only a different lesson resets the picks; a save's echo doesn't.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [lessonId]);

  const tier = picks?.tier ?? viewTier;
  const parts = tierParts(chapter, tier);
  const current: Picks = picks ?? {
    tier,
    sections: null,
    problems: null,
    practice: null,
    hidden_slides: [],
    practice_visible: 5,
    practice_more: true,
  };

  const replaceLesson = useCallback(
    (saved: TeachLesson) =>
      setBook((b) => ({
        ...b,
        chapters: b.chapters.map((c) => (c.slug === saved.chapter_slug ? { ...c, lessons: c.lessons.map((l) => (l.id === saved.id ? saved : l)) } : c)),
      })),
    [setBook],
  );

  /** Applies one change: at once on screen, then to the server, one save at a time. */
  const apply = useCallback(
    (patch: Partial<Picks>) => {
      setError(null);
      if (!lesson) {
        // The first pick makes the lesson, as a draft.
        if (creating) return;
        setCreating(true);
        const fields: LessonFields = { ...(patch as LessonFields) };
        delete (fields as { tier?: Tier }).tier;
        createLesson(lens, chapter.slug, patch.tier ?? tier, fields)
          .then((made) => {
            const next = new URLSearchParams(params);
            next.set("lesson", String(made.id));
            setParams(next, { replace: true });
            onBookChange();
          })
          .catch(setError)
          .finally(() => setCreating(false));
        return;
      }
      setPicks((p) => ({ ...(p ?? current), ...patch }));
      setSaving((n) => n + 1);
      const id = lesson.id;
      queue.current = queue.current
        .then(() => teachApi.update(id, patch as LessonFields))
        .then((saved) => replaceLesson(saved))
        .catch((caught) => {
          setError(caught);
          // Put the picks back the way the server still has them.
          teachApi
            .lesson(id)
            .then((fresh) => {
              replaceLesson(fresh);
              setPicks(picksOf(fresh));
            })
            .catch(() => undefined);
        })
        .finally(() => setSaving((n) => n - 1));
    },
    // `current` is derived from picks each render.
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [lesson, creating, lens, chapter.slug, tier, params, setParams, onBookChange, replaceLesson, picks],
  );

  function pickTier(next: Tier) {
    if (!chapter.tiers[next] || next === tier) return;
    if (!lesson) {
      setViewTier(next);
      return;
    }
    const followed = followTier(current, current.tier, next, chapter);
    setPicks((p) => ({ ...(p ?? current), ...followed, tier: next }));
    apply({ tier: next });
  }

  async function run(action: () => Promise<unknown>, after?: () => void) {
    setError(null);
    try {
      await queue.current;
      await action();
      after?.();
      onBookChange();
    } catch (caught) {
      setError(caught);
    }
  }

  const index = book.chapters.findIndex((c) => c.slug === chapter.slug);
  const prev = book.chapters[index - 1];
  const next = book.chapters[index + 1];
  const selectedOnly = scope === "selected";
  const tally = counts(current, parts);
  const lecture = chapter.lectures[tier] ?? null;
  // The book shows the student slides first, as students get them. The
  // teacher can switch to the teacher slides; each set has its own hidden ids.
  const [slideSet, setSlideSet] = useSlideSet("book", "student", true);
  const studentCount = tierSlides(chapter, tier, "student").length;
  const teacherCount = tierSlides(chapter, tier, "teacher").length;
  const tierDeck = tierSlides(chapter, tier, slideSet);
  const info = overview.chapters.find((c) => c.slug === chapter.slug);

  // Slides tied to a section sit with it. The rest sit together at the top.
  const sectionIds = new Set([...parts.core, ...parts.deep].map((s) => s.id));
  const slidesFor = (id: string) => tierDeck.filter((s) => s.book_section === id);
  const loose = tierDeck.filter((s) => !s.book_section || !sectionIds.has(s.book_section));

  const chosen = new Set(chosenSections(current, parts));
  const included = !!lesson;
  const hasProgress = !!lesson && lesson.progress_summary.in_progress + lesson.progress_summary.completed > 0;

  return (
    <div data-tier={tier}>
      <nav aria-label="Breadcrumb" className="flex flex-wrap items-center gap-x-1.5 text-[13px] text-ink-3">
        <Link to={`/teach/book${lensQuery(lens)}`} className="hover:text-ink">
          Teaching book
        </Link>
        <span className="text-ink-4">/</span>
        <span className="text-ink-2">{book.class?.name ?? "Standalone lessons"}</span>
        <span className="flex-1" />
        {prev && (
          <Link to={`/teach/book/${prev.slug}${lensQuery(lens)}`} className="rounded px-1.5 py-0.5 hover:bg-chrome hover:text-ink" title={prev.title}>
            ← {prev.index}
          </Link>
        )}
        {next && (
          <Link to={`/teach/book/${next.slug}${lensQuery(lens)}`} className="rounded px-1.5 py-0.5 hover:bg-chrome hover:text-ink" title={next.title}>
            {next.index} →
          </Link>
        )}
      </nav>

      <header className="mt-2">
        <p className="text-[12.5px] text-ink-3">
          Chapter {entry.index} · {splitPart(chapter.part).name}
        </p>
        <h1 className="mt-0.5 font-serif text-[1.9rem] font-semibold leading-tight tracking-[-0.015em] text-ink">{chapter.title}</h1>
        {chapter.question && <p className="mt-1 font-serif text-[1.08rem] italic leading-snug text-ink-3">{chapter.question}</p>}
      </header>

      <div className="mt-4">{bar}</div>

      {/* What the class has of this chapter, and what to do with it. */}
      <div className="z-20 -mx-4 mt-4 sm:sticky sm:top-0 border-y border-rule bg-[color-mix(in_oklab,var(--canvas)_92%,transparent)] px-4 py-2.5 backdrop-blur-md sm:mx-0 sm:rounded-xl sm:border sm:px-3">
        <div className="flex flex-wrap items-center gap-2">
          {lesson ? (
            <>
              {lessons.length > 1 ? (
                <select
                  aria-label="The lesson you're editing"
                  value={lesson.id}
                  onChange={(event) => {
                    const out = new URLSearchParams(params);
                    out.set("lesson", event.target.value);
                    setParams(out, { replace: true });
                  }}
                  className="field w-auto! max-w-64 py-1! text-[13px]!"
                >
                  {lessons.map((l) => (
                    <option key={l.id} value={l.id}>
                      {l.title} ({l.status === "draft" ? "draft" : l.status}
                      {l.scheduled_on ? `, ${formatDate(l.scheduled_on)}` : ""})
                    </option>
                  ))}
                </select>
              ) : (
                <Link to={`/teach/lessons/${lesson.id}`} className="min-w-0 truncate text-[13.5px] font-medium text-ink hover:text-accent">
                  {lesson.title}
                </Link>
              )}
              <StatusChip status={lesson.status} />
              <span className="text-[12px] text-ink-4" aria-live="polite">
                {saving > 0 ? "Saving…" : "Saved"}
              </span>
            </>
          ) : (
            <span className="text-[13px] text-ink-3">
              Not in {book.class ? book.class.name : "your standalone lessons"} yet. {creating ? "Including…" : "Include it, or tick anything below."}
            </span>
          )}
          <span className="flex-1" />
          <TierPicker chapter={chapter} tier={tier} onPick={pickTier} />
        </div>
        <div className="mt-2 flex flex-wrap items-center gap-2">
          <span className="w-full min-w-0 text-[12px] text-ink-3 sm:w-auto sm:flex-1">
            {tally.core[0]}/{tally.core[1]} sections
            {tally.deep[1] > 0 && ` · ${tally.deep[0]}/${tally.deep[1]} deep`}
            {tally.slides[1] > 0 && ` · ${tally.slides[0]}/${tally.slides[1]} student slides`}
            {tally.teacherSlides[1] > 0 && ` · ${tally.teacherSlides[0]}/${tally.teacherSlides[1]} teacher slides`}
            {` · ${tally.problems[0]}/${tally.problems[1]} problems`}
            {tally.practice[1] > 0 && ` · ${tally.practice[0]}/${tally.practice[1]} practice`}
          </span>
          {lesson ? (
            <>
              {lesson.status === "draft" ? (
                <button type="button" className="btn btn-primary min-h-8!" onClick={() => void run(() => teachApi.update(lesson.id, { status: "planned" }))}>
                  Publish
                </button>
              ) : (
                <button type="button" className="btn btn-ghost min-h-8!" onClick={() => void run(() => teachApi.update(lesson.id, { status: "draft" }))}>
                  Unpublish
                </button>
              )}
              <button type="button" className="btn btn-secondary min-h-8!" onClick={() => void run(async () => undefined, () => navigate(`/teach/present/${lesson.id}`))}>
                Present
              </button>
              <Link to={`/teach/lessons/${lesson.id}`} className="btn btn-ghost min-h-8!">
                Edit details
              </Link>
              <button
                type="button"
                className="btn btn-ghost min-h-8!"
                title="Another lesson for this chapter, such as a second session"
                onClick={() =>
                  void run(
                    () =>
                      createLesson(lens, chapter.slug, tier, {}).then((made) => {
                        const out = new URLSearchParams(params);
                        out.set("lesson", String(made.id));
                        setParams(out, { replace: true });
                      }),
                  )
                }
              >
                Add lesson
              </button>
              <ConfirmButton
                label="Leave out"
                confirm={hasProgress ? "Delete it and its progress?" : "Delete this lesson?"}
                className="btn btn-ghost min-h-8!"
                onConfirm={() =>
                  void run(
                    () => api.deleteLesson(lesson.id),
                    () => {
                      const out = new URLSearchParams(params);
                      out.delete("lesson");
                      setParams(out, { replace: true });
                    },
                  )
                }
              />
            </>
          ) : (
            <button type="button" className="btn btn-primary min-h-8!" disabled={creating} onClick={() => apply({})}>
              {creating ? "Including…" : "Include chapter"}
            </button>
          )}
        </div>
        {error ? (
          <div className="mt-1.5">
            <ErrorLine error={error} />
          </div>
        ) : null}
      </div>

      {!chapter.tiers[tier] ? (
        <p className="mt-8 text-[14px] text-ink-3">This chapter isn't written at the {TIER_LABEL[tier].toLowerCase()} level.</p>
      ) : selectedOnly && !included ? (
        <div className="mt-8">
          <Empty title="Nothing selected in this chapter">Switch to Whole book to see everything it holds, or include the chapter.</Empty>
        </div>
      ) : (
        <div className="mt-6 space-y-8">
          {(studentCount > 0 || teacherCount > 0) && (
            <div className="flex flex-wrap items-center gap-x-3 gap-y-1.5">
              <SlideSetSwitch value={slideSet} onChange={setSlideSet} counts={{ student: studentCount, teacher: teacherCount }} />
              <p className="text-[12.5px] text-ink-4">
                {slideSet === "student"
                  ? "What students get: the lecture's frames."
                  : "Only you present these, with speaker notes. Students never get them."}
              </p>
            </div>
          )}
          {loose.length > 0 && (!selectedOnly || loose.some((s) => slideShown(current, s.id))) && (
            <Block
              title={slideSet === "student" ? "Student slides" : "Teacher slides"}
              meta={`${plural(tierDeck.length, "slide")}${lecture ? ` · ${Math.round(lecture.video.duration / 60)} min lecture` : ""}`}
            >
              <SlideRow slides={loose} picks={current} selectedOnly={selectedOnly} onToggle={(id) => apply({ hidden_slides: toggleSlide(current, id) })} />
            </Block>
          )}
          {tierDeck.length === 0 && tier !== "research" && (
            <p className="text-[13px] text-ink-4">
              {slideSet === "student"
                ? "This level's lecture isn't ready yet, so it has no student slides."
                : "This level has no teacher slides yet."}
            </p>
          )}

          <Block
            title="Reading"
            meta={`${tally.core[0]} of ${tally.core[1]}`}
            actions={
              <GroupActions
                onAll={() => apply({ sections: normalSections([...parts.core.map((s) => s.id), ...parts.deep.filter((s) => chosen.has(s.id)).map((s) => s.id)], parts) })}
                onNone={() => apply({ sections: normalSections(parts.deep.filter((s) => chosen.has(s.id)).map((s) => s.id), parts) })}
              />
            }
          >
            <ul className="space-y-2">
              {parts.core.map((section, i) =>
                selectedOnly && !chosen.has(section.id) ? null : (
                  <SectionCard
                    key={section.id}
                    section={section}
                    number={`§${i + 1}`}
                    source={chapter.tiers[tier]!.body}
                    on={chosen.has(section.id)}
                    onToggle={() => apply({ sections: toggleSection(current, parts, section.id) })}
                    slides={slidesFor(section.id)}
                    picks={current}
                    selectedOnly={selectedOnly}
                    onSlide={(id) => apply({ hidden_slides: toggleSlide(current, id) })}
                  />
                ),
              )}
            </ul>
          </Block>

          {parts.deep.length > 0 && (!selectedOnly || tally.deep[0] > 0) && (
            <Block
              title="Going deeper"
              meta={`${tally.deep[0]} of ${tally.deep[1]}${chapter.tiers[tier]?.deep?.minutes ? ` · ${chapter.tiers[tier]!.deep!.minutes} min` : ""}`}
              actions={
                <GroupActions
                  onAll={() => apply({ sections: normalSections([...chosen, ...parts.deep.map((s) => s.id)], parts) })}
                  onNone={() => apply({ sections: normalSections([...chosen].filter((id) => !id.startsWith("d-")), parts) })}
                />
              }
            >
              <ul className="space-y-2">
                {parts.deep.map((section, i) =>
                  selectedOnly && !chosen.has(section.id) ? null : (
                    <SectionCard
                      key={section.id}
                      section={section}
                      number={`D${i + 1}`}
                      source={chapter.tiers[tier]!.deep!.body}
                      deep
                      on={chosen.has(section.id)}
                      onToggle={() => apply({ sections: toggleSection(current, parts, section.id) })}
                      slides={slidesFor(section.id)}
                      picks={current}
                      selectedOnly={selectedOnly}
                      onSlide={(id) => apply({ hidden_slides: toggleSlide(current, id) })}
                    />
                  ),
                )}
              </ul>
            </Block>
          )}

          <ProblemsBlock chapter={chapter} tier={tier} picks={current} selectedOnly={selectedOnly} apply={apply} />

          {info && (
            <p className="text-[12.5px] text-ink-4">
              <Link to={`/book/${chapter.slug}`} className="text-accent hover:underline">
                Read the chapter as students see it
              </Link>
              {lesson && (
                <>
                  {" · "}
                  <Link to={`/teach/lessons/${lesson.id}`} className="text-accent hover:underline">
                    Open the full lesson editor
                  </Link>
                </>
              )}
            </p>
          )}
        </div>
      )}
    </div>
  );
}

/** Each level's short name, for the level picker at phone width. */
const TIER_SHORT: Record<Tier, string> = { school: "S", undergrad: "UG", postgrad: "PG", research: "R" };

function TierPicker({ chapter, tier, onPick }: { chapter: Chapter; tier: Tier; onPick: (tier: Tier) => void }) {
  return (
    <div role="radiogroup" aria-label="Level" className="inline-flex gap-0.5 rounded-lg bg-chrome p-[3px] shadow-[inset_0_0_0_1px_var(--rule)]">
      {TIERS.map((t) => (
        <button
          key={t}
          type="button"
          role="radio"
          aria-checked={t === tier}
          disabled={!chapter.tiers[t]}
          onClick={() => onPick(t)}
          title={!chapter.tiers[t] && chapter.dedicated ? `${TIER_LABEL[t]}: not at this level` : TIER_LABEL[t]}
          aria-label={!chapter.tiers[t] && chapter.dedicated ? `${TIER_LABEL[t]}, not at this level` : TIER_LABEL[t]}
          className={`flex min-h-7 items-center gap-1.5 rounded-md px-2 text-[12.5px] font-medium transition-colors disabled:opacity-35 ${
            t === tier ? "bg-raise text-ink shadow-[inset_0_0_0_1px_var(--rule-strong)]" : "text-ink-3 hover:text-ink"
          }`}
        >
          <TierDot tier={t} />
          <span className="sm:hidden">{TIER_SHORT[t]}</span>
          <span className="hidden sm:inline">{TIER_LABEL[t]}</span>
        </button>
      ))}
    </div>
  );
}

function Block({ title, meta, actions, children }: { title: string; meta?: string; actions?: ReactNode; children: ReactNode }) {
  return (
    <section>
      <div className="mb-2.5 flex flex-wrap items-baseline gap-x-3 gap-y-1 border-b border-rule-strong pb-1.5">
        <h2 className="font-serif text-[1.2rem] font-semibold text-ink">{title}</h2>
        {meta && <span className="text-[12.5px] tabular-nums text-ink-4">{meta}</span>}
        <span className="flex-1" />
        {actions}
      </div>
      {children}
    </section>
  );
}

function GroupActions({ onAll, onNone, allLabel = "Include all", noneLabel = "Leave all out" }: { onAll: () => void; onNone: () => void; allLabel?: string; noneLabel?: string }) {
  return (
    <span className="flex gap-1">
      <button type="button" className="btn btn-ghost min-h-7! px-2! text-[12px]!" onClick={onAll}>
        {allLabel}
      </button>
      <button type="button" className="btn btn-ghost min-h-7! px-2! text-[12px]!" onClick={onNone}>
        {noneLabel}
      </button>
    </span>
  );
}

/** An include switch that reads as a checkbox to assistive technology. */
function Include({ on, onToggle, label }: { on: boolean; onToggle: () => void; label: string }) {
  return (
    <button
      type="button"
      role="switch"
      aria-checked={on}
      aria-label={`Include ${label}`}
      onClick={onToggle}
      className={`relative inline-flex h-5 w-9 shrink-0 items-center rounded-full transition-colors ${on ? "bg-accent" : "bg-sunk shadow-[inset_0_0_0_1px_var(--rule-strong)]"}`}
    >
      <span className={`absolute size-4 rounded-full bg-raise shadow transition-transform ${on ? "translate-x-[18px]" : "translate-x-0.5"}`} />
    </button>
  );
}

function SectionCard({
  section,
  number,
  source,
  deep = false,
  on,
  onToggle,
  slides,
  picks,
  selectedOnly,
  onSlide,
}: {
  section: Section;
  number: string;
  source: string;
  deep?: boolean;
  on: boolean;
  onToggle: () => void;
  slides: Slide[];
  picks: Selection;
  selectedOnly: boolean;
  onSlide: (id: string) => void;
}) {
  const [open, setOpen] = useState(false);
  const text = useMemo(() => {
    if (!open) return "";
    const lines = source.split("\n");
    let fenced = false;
    let inside = false;
    const out: string[] = [];
    for (const line of lines) {
      if (/^\s*```/.test(line)) fenced = !fenced;
      const heading = !fenced ? /^## (.+?)\s*$/.exec(line) : null;
      if (heading) {
        if (inside) break;
        inside = heading[1] === section.title;
        continue;
      }
      if (inside) out.push(line);
    }
    return out.join("\n");
  }, [open, source, section.title]);

  return (
    <li className={`rounded-lg transition-colors ${on ? "bg-raise shadow-[inset_0_0_0_1px_var(--rule-strong)]" : "bg-chrome shadow-[inset_0_0_0_1px_var(--rule)]"}`}>
      <div className="flex items-start gap-3 px-3 py-2.5">
        <span className="pt-0.5">
          <Include on={on} onToggle={onToggle} label={section.title} />
        </span>
        <span className="w-8 shrink-0 pt-0.5 text-[12.5px] tabular-nums text-ink-4">{number}</span>
        <div className="min-w-0 flex-1">
          <button type="button" onClick={() => setOpen((v) => !v)} aria-expanded={open} className="flex w-full items-start gap-2 text-left">
            <span className={`min-w-0 flex-1 text-[14.5px] font-medium leading-snug ${on ? "text-ink" : "text-ink-3"}`}>
              <Markdown variant="inline">{section.title}</Markdown>
            </span>
            {!deep && section.kind !== "concept" && <span className="shrink-0 pt-0.5 text-[11.5px] text-ink-4">{KIND_LABEL[section.kind]}</span>}
            <span className="pt-1">
              <Chevron open={open} />
            </span>
          </button>
          {slides.length > 0 && (
            <div className="mt-2">
              <SlideRow slides={slides} picks={picks} selectedOnly={selectedOnly} onToggle={onSlide} small />
            </div>
          )}
          {open && (
            <div className="mt-3 max-h-[28rem] overflow-y-auto overscroll-contain rounded-md border-t border-rule pt-3">
              <Markdown variant={deep ? "deep" : "plain"}>{text}</Markdown>
            </div>
          )}
        </div>
      </div>
    </li>
  );
}

function SlideRow({
  slides,
  picks,
  selectedOnly,
  onToggle,
  small = false,
}: {
  slides: Slide[];
  picks: Selection;
  selectedOnly: boolean;
  onToggle: (id: string) => void;
  small?: boolean;
}) {
  const shown = selectedOnly ? slides.filter((s) => slideShown(picks, s.id)) : slides;
  if (shown.length === 0) return null;
  return (
    <ul className={`grid gap-2 ${small ? "grid-cols-3 sm:grid-cols-4 lg:grid-cols-5" : "grid-cols-2 sm:grid-cols-3 lg:grid-cols-4"}`}>
      {shown.map((section) => {
        const id = section.id;
        const on = slideShown(picks, id);
        return (
          <li key={id}>
            <button
              type="button"
              role="switch"
              aria-checked={on}
              aria-label={`Include slide: ${section.title}`}
              onClick={() => onToggle(id)}
              className={`block w-full overflow-hidden rounded-md text-left transition ${on ? "shadow-[inset_0_0_0_2px_var(--accent)]" : "opacity-45 grayscale shadow-[inset_0_0_0_1px_var(--rule-strong)]"}`}
            >
              <SlideThumb slide={section} />
              <span className={`block truncate bg-raise px-1.5 py-1 text-ink-2 ${small ? "text-[10.5px]" : "text-[11.5px]"}`}>
                <span aria-hidden className={on ? "text-accent" : "text-ink-4"}>
                  {on ? "● " : "○ "}
                </span>
                {section.title}
              </span>
            </button>
          </li>
        );
      })}
    </ul>
  );
}

function ProblemsBlock({
  chapter,
  tier,
  picks,
  selectedOnly,
  apply,
}: {
  chapter: Chapter;
  tier: Tier;
  picks: Picks;
  selectedOnly: boolean;
  apply: (patch: Partial<Picks>) => void;
}) {
  const parts = tierParts(chapter, tier);
  const [filter, setFilter] = useState<ProblemFilter>(NO_FILTER);
  const problemOf = (ref: ProblemRef): Problem | null => resolveRef(chapter, ref)?.problem ?? null;
  const every = [...parts.classwork, ...parts.homework, ...parts.pool].map(problemOf).filter((p): p is Problem => !!p);
  if (every.length === 0) return tier === "research" ? null : <p className="text-[13px] text-ink-4">This level has no problems.</p>;
  const setRefs = new Set(chosenProblems(picks, parts));
  const pool = chosenPractice(picks, parts);
  const poolSet = new Set(pool);
  const filtering = filterActive(filter);
  const visible = (refs: ProblemRef[], chosen: Set<ProblemRef>) =>
    refs.filter((ref) => {
      const p = problemOf(ref);
      return !!p && matches(p, filter) && (!selectedOnly || chosen.has(ref));
    });

  return (
    <section>
      <div className="mb-2.5 border-b border-rule-strong pb-1.5">
        <h2 className="font-serif text-[1.2rem] font-semibold text-ink">Problems</h2>
      </div>
      <ProblemFilterBar problems={every} filter={filter} onChange={setFilter} idPrefix="book" />
      {(["classwork", "homework"] as const).map((kind) => {
        const refs = parts[kind];
        if (!refs.length) return null;
        const shown = visible(refs, setRefs);
        return (
          <div key={kind} className="mt-5">
            <div className="flex flex-wrap items-baseline gap-2">
              <h3 className="text-[13.5px] font-semibold text-ink">{kind === "classwork" ? "Classwork" : "Homework"}</h3>
              <span className="text-[12px] tabular-nums text-ink-4">
                {refs.filter((r) => setRefs.has(r)).length} of {refs.length}
              </span>
              <span className="flex-1" />
              <GroupActions
                allLabel={filtering ? "Include shown" : "Include all"}
                noneLabel={filtering ? "Leave shown out" : "Leave all out"}
                onAll={() => apply({ problems: normalProblems([...setRefs, ...(filtering ? shown : refs)], parts) })}
                onNone={() => {
                  const drop = new Set(filtering ? shown : refs);
                  apply({ problems: normalProblems([...setRefs].filter((r) => !drop.has(r)), parts) });
                }}
              />
            </div>
            <ProblemList refs={shown} chosen={setRefs} problemOf={problemOf} onToggle={(ref) => apply({ problems: toggleProblem(picks, parts, ref) })} />
          </div>
        );
      })}
      {parts.pool.length > 0 && (
        <div className="mt-5">
          <div className="flex flex-wrap items-baseline gap-2">
            <h3 className="text-[13.5px] font-semibold text-ink">Practice pool</h3>
            <span className="text-[12px] tabular-nums text-ink-4">
              {pool.length} of {parts.pool.length}
            </span>
            <span className="flex-1" />
            <GroupActions
              allLabel={filtering ? "Include shown" : "Include all"}
              noneLabel={filtering ? "Leave shown out" : "Leave all out"}
              onAll={() => apply({ practice: normalPractice([...pool, ...(filtering ? visible(parts.pool, poolSet) : parts.pool)], parts) })}
              onNone={() => {
                const drop = new Set(filtering ? visible(parts.pool, poolSet) : parts.pool);
                apply({ practice: pool.filter((r) => !drop.has(r)) });
              }}
            />
          </div>
          <div className="mt-2 flex flex-wrap items-center gap-x-4 gap-y-2 rounded-lg bg-chrome px-3 py-2 text-[12.5px] text-ink-2 shadow-[inset_0_0_0_1px_var(--rule)]">
            <label className="flex items-center gap-2">
              Students see
              <input
                type="number"
                min={1}
                max={50}
                value={picks.practice_visible}
                onChange={(event) => {
                  const n = Math.round(Number(event.target.value));
                  if (n >= 1 && n <= 50) apply({ practice_visible: n });
                }}
                className="field w-16! py-1! text-center"
                aria-label="How many practice problems a student sees first"
              />
              first
            </label>
            <label className="flex items-center gap-2">
              <input type="checkbox" checked={picks.practice_more} onChange={(event) => apply({ practice_more: event.target.checked })} className="size-4 accent-[var(--accent)]" />
              Allow Solve more
            </label>
            <span className="text-ink-4">Students meet the pool in the order you include it.</span>
          </div>
          <ProblemList
            refs={visible(parts.pool, poolSet)}
            chosen={poolSet}
            order={pool}
            visibleFirst={picks.practice_visible}
            problemOf={problemOf}
            onToggle={(ref) => apply({ practice: togglePractice(picks, parts, ref) })}
          />
        </div>
      )}
    </section>
  );
}

function ProblemList({
  refs,
  chosen,
  order,
  visibleFirst,
  problemOf,
  onToggle,
}: {
  refs: ProblemRef[];
  chosen: Set<ProblemRef>;
  order?: ProblemRef[];
  visibleFirst?: number;
  problemOf: (ref: ProblemRef) => Problem | null;
  onToggle: (ref: ProblemRef) => void;
}) {
  const [open, setOpen] = useState<string | null>(null);
  if (refs.length === 0) return <p className="mt-2 text-[13px] text-ink-4">Nothing here matches.</p>;
  return (
    <ul className="mt-2 divide-y divide-rule rounded-lg shadow-[inset_0_0_0_1px_var(--rule)]">
      {refs.map((ref) => {
        const problem = problemOf(ref)!;
        const on = chosen.has(ref);
        const at = order ? order.indexOf(ref) : -1;
        return (
          <li key={ref} className={on ? "" : "bg-chrome"}>
            <div className="flex items-start gap-3 px-3 py-2.5">
              <span className="pt-0.5">
                <Include on={on} onToggle={() => onToggle(ref)} label={problem.title} />
              </span>
              <span className="w-6 shrink-0 pt-0.5 text-[12.5px] tabular-nums text-ink-4">{Number(ref.split(":")[2]) + 1}</span>
              <div className="min-w-0 flex-1">
                <button type="button" onClick={() => setOpen((v) => (v === ref ? null : ref))} aria-expanded={open === ref} className="flex w-full items-start gap-2 text-left">
                  <span className={`min-w-0 flex-1 text-[13.5px] leading-snug ${on ? "text-ink" : "text-ink-3"}`}>
                    <Markdown variant="inline">{problem.title}</Markdown>
                  </span>
                  {at >= 0 && visibleFirst !== undefined && (
                    <span className={`shrink-0 text-[11px] tabular-nums ${at < visibleFirst ? "text-good" : "text-ink-4"}`}>
                      {at < visibleFirst ? `Shown ${at + 1}` : `More ${at + 1}`}
                    </span>
                  )}
                  <span className="pt-1">
                    <Chevron open={open === ref} />
                  </span>
                </button>
                <span className="mt-1 block">
                  <ProblemChips problem={problem} />
                </span>
                {open === ref && (
                  <div className="mt-2 space-y-2 border-t border-rule pt-2 text-[14px]">
                    <Markdown variant="plain">{problem.problem}</Markdown>
                    {problem.choices.length > 0 && (
                      <ol className="list-[upper-alpha] pl-5 text-[13.5px] text-ink-2">
                        {problem.choices.map((choice, i) => (
                          <li key={i}>
                            <Markdown variant="inline">{choice}</Markdown>
                          </li>
                        ))}
                      </ol>
                    )}
                    {problem.answer && (
                      <div className="rounded-md bg-chrome px-3 py-2 shadow-[inset_0_0_0_1px_var(--rule)]">
                        <p className="text-[11.5px] font-semibold text-ink-3">Answer</p>
                        <Markdown variant="plain">{problem.answer}</Markdown>
                      </div>
                    )}
                  </div>
                )}
              </div>
            </div>
          </li>
        );
      })}
    </ul>
  );
}
