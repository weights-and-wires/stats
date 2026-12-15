import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Link, useLocation, useNavigate, useParams, useSearchParams } from "react-router-dom";

import Annotator from "../components/Annotator";
import CheckYourself from "../components/CheckYourself";
import LecturePlayer, { minutes } from "../components/LecturePlayer";
import Markdown from "../components/Markdown";
import Problems from "../components/Problems";
import SlateButton from "../components/SlateButton";
import { useTeacherSlideCounts } from "../components/SlideSetSwitch";
import TierSwitch, { LEVEL_NAME, LevelTag, TIER_LABEL, TierDot, writtenFor } from "../components/TierSwitch";
import {
  api,
  nearestTier,
  tierSlides,
  TIERS,
  type Chapter,
  type Lecture,
  type StudentLesson,
  type Tier,
  type TierInfo,
} from "../lib/api";
import { useAuth } from "../lib/auth";
import { KIND_LABEL, sections as readSections } from "../lib/outline";
import { splitPart } from "../lib/parts";
import { useStudyTracker } from "../lib/study";
import { chapterLessons, useCourse } from "./course/useCourse";

type Props = {
  tier: Tier;
  onTier: (tier: Tier) => void;
  tierInfo: TierInfo[];
  isRead: (slug: string) => Tier | undefined;
  onRead: (slug: string, tier: Tier | null) => void;
};

const FOCUS_KEY = "stats.reader.focus";

/**
 * A section is the one being read once its top passes this line: a third of
 * the way down the pane, where the eye rests, and never above the sticky bar.
 */
function readLine(pane: HTMLElement): number {
  return Math.max(120, pane.clientHeight * 0.3);
}

function rememberedFocus(): boolean {
  try {
    return window.localStorage.getItem(FOCUS_KEY) === "1";
  } catch {
    return false;
  }
}

/** True when a key press belongs to a field rather than to the page. */
function typing(target: EventTarget | null): boolean {
  const node = target as HTMLElement | null;
  return !!node && (node.isContentEditable || ["INPUT", "TEXTAREA", "SELECT"].includes(node.tagName));
}

/** The tiers that have lectures. The research tier has none. */
const LECTURE_TIERS: Tier[] = ["school", "undergrad", "postgrad"];

export default function ChapterPage({ tier: preferred, onTier, tierInfo, isRead, onRead }: Props) {
  const { slug = "" } = useParams();
  const navigate = useNavigate();
  const [params] = useSearchParams();
  // Everyone reads with the student slides. A teacher also gets links to the
  // teacher slides, which nobody else can open.
  const { user } = useAuth();
  const teacherCounts = useTeacherSlideCounts(user?.role === "teacher");
  // A link that ends `#lecture` opens the page with the lecture playing.
  const [watching, setWatching] = useState(() => window.location.hash === "#lecture");
  // And one that ends `#advanced-lecture` opens it with the advanced lecture playing.
  const [watchingAdvanced, setWatchingAdvanced] = useState(() => window.location.hash === "#advanced-lecture");

  // A link such as the lectures index's can name the level to open at, with
  // `?tier=`. It becomes the reader's level, and the address drops it.
  const askedTier = params.get("tier");
  useEffect(() => {
    if (!askedTier) return;
    if ((TIERS as readonly string[]).includes(askedTier) && askedTier !== preferred) onTier(askedTier as Tier);
    const copy = new URLSearchParams(params);
    copy.delete("tier");
    const search = copy.toString();
    // Keep the hash, which may ask for the lecture.
    navigate({ search: search ? `?${search}` : "", hash: window.location.hash }, { replace: true });
  }, [askedTier, navigate, onTier, params, preferred]);
  useEffect(() => {
    setWatching(window.location.hash === "#lecture");
    setWatchingAdvanced(window.location.hash === "#advanced-lecture");
  }, [slug]);
  const scroller = useRef<HTMLElement>(null);
  const [chapter, setChapter] = useState<Chapter | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [progress, setProgress] = useState(0);
  const [current, setCurrent] = useState(-1);
  const [read, setRead] = useState<Set<number>>(new Set());
  const [focus, setFocus] = useState(rememberedFocus);
  const [menuOpen, setMenuOpen] = useState(false);

  useEffect(() => {
    let live = true;
    setChapter(null);
    setError(null);
    api
      .chapter(slug)
      .then((body) => live && setChapter(body))
      .catch(() => live && setError("That chapter is not in the book."));
    return () => {
      live = false;
    };
  }, [slug]);

  // The level the page shows. A topic written for some levels only opens at
  // the nearest level it has when the reader's own level isn't one of them,
  // and the reader's saved level stays as it was. A chapter written at every
  // level that is missing a text is still being written, and says so instead.
  const tier: Tier = chapter?.dedicated ? nearestTier(chapter.available, preferred) : preferred;
  const fallback = chapter !== null && tier !== preferred;
  // The demos and the level markers draw in the level shown, so the page
  // takes it over from the reader's saved level while it falls back.
  useEffect(() => {
    if (!fallback) return;
    const root = document.documentElement;
    root.setAttribute("data-tier", tier);
    return () => root.setAttribute("data-tier", preferred);
  }, [fallback, tier, preferred]);

  const body = chapter?.tiers[tier];
  // A student's active time and the parts they see, for their teacher.
  useStudyTracker(chapter && body ? chapter.slug : null, body ? tier : null);
  // The core sections, then the deep ones, in the order they appear on the page.
  const core = useMemo(() => (body ? readSections(body.body) : []), [body]);
  const outline = useMemo(
    () => (body?.deep ? [...core, ...readSections(body.deep.body, true)] : core),
    [body, core],
  );

  // A student's lessons from this chapter. The sections they cover at the
  // level being read are marked on the page, so the full book shows what the
  // teacher shared.
  const { course } = useCourse();
  const lessons = useMemo(() => chapterLessons(course, slug), [course, slug]);
  const atTier = useMemo(() => lessons.filter((lesson) => lesson.tier === tier), [lessons, tier]);
  const shared = useMemo(() => {
    const ids = new Set<string>();
    for (const lesson of atTier) for (const id of lesson.sections ?? core.map((section) => section.id)) ids.add(id);
    return ids;
  }, [atTier, core]);
  useEffect(() => {
    const pane = scroller.current;
    if (!pane) return;
    pane.querySelectorAll<HTMLElement>("section[data-section]").forEach((node) => {
      node.toggleAttribute("data-shared", shared.has(node.id));
    });
  }, [shared, chapter, tier]);

  // Work out which section is on screen, how far through the chapter the
  // reader is, and which sections they have scrolled past. The section classes
  // are set on the DOM directly, so the long Markdown body never rerenders.
  const measure = useCallback(() => {
    const pane = scroller.current;
    if (!pane) return;
    const max = pane.scrollHeight - pane.clientHeight;
    setProgress(max > 0 ? Math.min(1, pane.scrollTop / max) : 1);

    const top = pane.getBoundingClientRect().top + readLine(pane);
    const nodes = Array.from(pane.querySelectorAll<HTMLElement>("section[data-section]"));
    let now = -1;
    const passed = new Set<number>();
    nodes.forEach((node, index) => {
      const box = node.getBoundingClientRect();
      if (box.top <= top) now = index;
      if (box.bottom <= top || (max > 0 && pane.scrollTop >= max - 4)) passed.add(index);
    });
    nodes.forEach((node, index) => {
      node.classList.toggle("is-current", index === now);
      node.classList.toggle("is-read", passed.has(index));
    });
    // Above the first section, the introduction is what is being read.
    pane.querySelectorAll(".lesson-intro").forEach((node) => node.classList.toggle("is-current", now === -1));
    setCurrent(now);
    setRead((previous) =>
      previous.size === passed.size && [...passed].every((i) => previous.has(i)) ? previous : passed,
    );
  }, []);

  // A new chapter starts at the top, and so does a change of level: the
  // reader is starting the same argument again from a different height.
  useEffect(() => {
    const pane = scroller.current;
    if (!pane) return;
    pane.scrollTop = 0;
    let frame = 0;
    const onScroll = () => {
      cancelAnimationFrame(frame);
      frame = requestAnimationFrame(measure);
    };
    pane.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", onScroll);
    // KaTeX, fonts, and the lazy demos settle the layout after the first paint.
    const settle = window.setTimeout(measure, 300);
    measure();
    return () => {
      cancelAnimationFrame(frame);
      window.clearTimeout(settle);
      pane.removeEventListener("scroll", onScroll);
      window.removeEventListener("resize", onScroll);
    };
  }, [chapter, tier, measure]);

  useEffect(() => {
    try {
      window.localStorage.setItem(FOCUS_KEY, focus ? "1" : "0");
    } catch {
      // Without storage the reader picks focus mode again next time.
    }
  }, [focus]);

  // F toggles focus mode, and [ and ] move between chapters, whenever the
  // keyboard is not busy in a field.
  useEffect(() => {
    function onKey(event: KeyboardEvent) {
      if (event.metaKey || event.ctrlKey || event.altKey || typing(event.target)) return;
      if (event.key === "f" || event.key === "F") setFocus((v) => !v);
      if (event.key === "Escape") setMenuOpen(false);
      const nav = chapter?.nav?.[tier] ?? chapter;
      if (event.key === "[" && nav?.prev) navigate(`/book/${nav.prev.slug}`);
      if (event.key === "]" && nav?.next) navigate(`/book/${nav.next.slug}`);
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [chapter, navigate, tier]);

  function jump(id: string) {
    setMenuOpen(false);
    scroller.current
      ?.querySelector<HTMLElement>(`#${CSS.escape(id)}`)
      ?.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  // The Problems button puts `#problems` in the address, so a link can open
  // the page there and Back returns to where the reader was in the text.
  const { hash } = useLocation();
  const beforeProblems = useRef<number | null>(null);
  const hasBody = !!body;
  useEffect(() => {
    const pane = scroller.current;
    if (!pane || !hasBody) return;
    if (hash === "#problems") {
      // Wait a frame, so a page that has just loaded has laid itself out.
      const frame = requestAnimationFrame(() =>
        pane.querySelector<HTMLElement>("#problems")?.scrollIntoView({ behavior: "smooth", block: "start" }),
      );
      return () => cancelAnimationFrame(frame);
    }
    if (beforeProblems.current !== null) {
      pane.scrollTo({ top: beforeProblems.current, behavior: "smooth" });
      beforeProblems.current = null;
    }
  }, [hash, hasBody]);

  function toProblems() {
    setMenuOpen(false);
    if (hash === "#problems") {
      jump("problems");
      return;
    }
    beforeProblems.current = scroller.current?.scrollTop ?? null;
    navigate({ search: window.location.search, hash: "problems" });
  }

  function toTop() {
    beforeProblems.current = null;
    scroller.current?.scrollTo({ top: 0, behavior: "smooth" });
    if (hash === "#problems") navigate({ search: window.location.search, hash: "" }, { replace: true });
  }

  if (error) {
    return (
      <div className="flex flex-1 items-center justify-center p-8 text-center">
        <div>
          <p className="font-serif text-lg text-ink">{error}</p>
          <Link to="/book" className="btn btn-secondary mt-4">
            Back to the contents
          </Link>
        </div>
      </div>
    );
  }

  if (!chapter) {
    return (
      <div className="flex flex-1 items-center justify-center text-[13px] text-ink-4" aria-busy="true">
        Loading the chapter…
      </div>
    );
  }

  const readAt = isRead(chapter.slug);
  // Prev, next, and "Chapter N of M" count the chapters at the level shown,
  // so a reader who stays on one level never lands on a topic it doesn't have.
  const nav = chapter.nav?.[tier] ?? chapter;
  const levels = chapter.levels ?? chapter.available;
  const part = splitPart(chapter.part);
  const here = current >= 0 ? outline[current] : null;
  const number = (index: number) => (index < core.length ? `§${index + 1}` : `D${index - core.length + 1}`);
  // The problem sets sit after the numbered sections, so the menu lists them
  // apart: they are work to do, not text to read past.
  const practice = body
    ? [
        { id: "classwork", title: "Classwork", count: body.problems.classwork.length },
        { id: "homework", title: "Homework", count: body.problems.homework.length },
        { id: "practice", title: "Practice", count: body.problems.practice?.length ?? 0 },
      ].filter((entry) => entry.count > 0)
    : [];
  const levelLabel = tierInfo.find((entry) => entry.tier === tier)?.label ?? TIER_LABEL[tier];
  const lecture = chapter.lectures?.[tier] ?? null;
  // The advanced undergraduate lecture, offered to undergraduate and postgraduate readers.
  const advanced = tier === "undergrad" || tier === "postgrad" ? (chapter.extra_lectures?.advanced ?? null) : null;
  // The level's student slides, the lecture's frames, which everyone gets.
  const slideCount = tierSlides(chapter, tier).length;
  const teacherCount = teacherCounts.get(`${chapter.slug}|${tier}`) ?? 0;
  const presentTeacher = `/slides/${chapter.slug}/${tier}?set=teacher`;

  return (
    <article
      ref={scroller}
      className="reader relative min-h-0 flex-1 overflow-y-auto overscroll-contain bg-canvas"
      data-focus={focus ? "" : undefined}
    >
      <div className="sticky top-0 z-20 border-b border-rule bg-[color-mix(in_oklab,var(--canvas)_88%,transparent)] backdrop-blur-md">
        <div className="reader-bar mx-auto flex h-11 items-center gap-1.5 px-3 sm:px-5">
          <div className="relative min-w-0 flex-1 xl:pointer-events-none xl:invisible">
            <button
              type="button"
              onClick={() => setMenuOpen((v) => !v)}
              aria-expanded={menuOpen}
              aria-haspopup="menu"
              disabled={outline.length === 0}
              className="flex min-h-9 w-full min-w-0 items-center gap-2 rounded-md px-2 text-left transition-colors hover:bg-[color-mix(in_oklab,var(--ink)_5%,transparent)]"
            >
              <span className="shrink-0 text-[12.5px] tabular-nums text-ink-4">
                {here ? number(current) : "Intro"}
              </span>
              <span className="min-w-0 flex-1 truncate text-[13px] font-medium text-ink-2">
                {here ? here.title : chapter.title}
              </span>
              <Chevron open={menuOpen} />
            </button>

            {menuOpen && (
              <div
                className="menu fade-in absolute inset-x-0 top-[calc(100%+6px)] max-h-[min(65vh,440px)] overflow-y-auto"
                role="menu"
              >
                <p className="px-2.5 pb-1.5 pt-1.5 text-[12px] text-ink-4">
                  On this page · {read.size} of {outline.length} read
                </p>
                <ul>
                  {outline.map((section, index) => (
                    <li key={section.id}>
                      {index === core.length && (
                        <p className="mt-1 border-t border-rule px-2.5 pb-1 pt-2 text-[11.5px] font-semibold text-ink-3">
                          Going deeper
                        </p>
                      )}
                      <button
                        type="button"
                        role="menuitem"
                        onClick={() => jump(section.id)}
                        aria-current={index === current ? "true" : undefined}
                        className="menu-item"
                      >
                        <span
                          className={`w-6 shrink-0 text-[12px] tabular-nums ${read.has(index) ? "text-good" : "text-ink-4"}`}
                        >
                          {read.has(index) ? <Tick /> : number(index)}
                        </span>
                        <span className="min-w-0 flex-1 truncate">{section.title}</span>
                        {shared.has(section.id) && (
                          <span className="size-1.5 shrink-0 rounded-full bg-accent" title="Shared with you" aria-label="Shared with you" role="img" />
                        )}
                        {section.kind !== "concept" && (
                          <span className="shrink-0 text-[11.5px] text-ink-4">{KIND_LABEL[section.kind]}</span>
                        )}
                      </button>
                    </li>
                  ))}
                </ul>
                {practice.length > 0 && (
                  <ul className="mt-1 border-t border-rule pt-1">
                    {practice.map((entry) => (
                      <li key={entry.id}>
                        <button type="button" role="menuitem" onClick={() => jump(entry.id)} className="menu-item">
                          <span className="w-6 shrink-0" />
                          <span className="min-w-0 flex-1 truncate">{entry.title}</span>
                          <span className="shrink-0 text-[11.5px] tabular-nums text-ink-4">{entry.count}</span>
                        </button>
                      </li>
                    ))}
                  </ul>
                )}
                <p className="mt-1 hidden border-t border-rule px-2.5 pb-1 pt-2 text-[11.5px] leading-relaxed text-ink-4 lg:block">
                  <span className="kbd">[</span> and <span className="kbd">]</span> move between chapters.{" "}
                  <span className="kbd">F</span> toggles focus.
                </p>
              </div>
            )}
          </div>

          {practice.length > 0 && (
            <a
              href="#problems"
              onClick={(event) => {
                event.preventDefault();
                toProblems();
              }}
              title="Jump to this level's problems"
              className="btn btn-secondary h-8 min-h-0! shrink-0 px-2.5! text-[13px]!"
            >
              <ProblemsIcon />
              Problems
            </a>
          )}

          {body && (slideCount > 0 || teacherCount > 0) && (
            <Link
              to={slideCount > 0 ? `/slides/${chapter.slug}/${tier}` : presentTeacher}
              aria-label={`Present the ${levelLabel.toLowerCase()} slides`}
              title={`Present the ${levelLabel.toLowerCase()} slides`}
              className="btn btn-ghost h-8 min-h-0! px-2!"
            >
              <SlidesIcon />
              <span className="hidden sm:inline">Slides</span>
            </Link>
          )}

          <button
            type="button"
            onClick={() => setFocus((v) => !v)}
            aria-pressed={focus}
            aria-label="Focus"
            title="Dim everything but the section you are reading (F)"
            className="btn btn-ghost h-8 min-h-0! px-2!"
          >
            <FocusIcon />
          </button>
        </div>
        <div className="h-0.5" aria-hidden>
          <div
            className="h-full origin-left bg-tier transition-transform duration-100 ease-linear"
            style={{ transform: `scaleX(${progress})` }}
          />
        </div>
      </div>

      <div className="reader-grid px-5 pb-16 pt-9 sm:px-8 lg:pt-12">
        <nav className="lesson-rail" aria-label="Sections in this chapter">
          <ul>
            <li>
              <button
                type="button"
                onClick={() => scroller.current?.scrollTo({ top: 0, behavior: "smooth" })}
                aria-current={current === -1 ? "true" : undefined}
              >
                Introduction
              </button>
            </li>
            {outline.map((section, index) => (
              <li key={section.id}>
                <button type="button" onClick={() => jump(section.id)} aria-current={index === current ? "true" : undefined}>
                  {section.title}
                </button>
              </li>
            ))}
            {practice.map((entry) => (
              <li key={entry.id}>
                <button type="button" onClick={() => jump(entry.id)}>
                  {entry.title}
                </button>
              </li>
            ))}
          </ul>
        </nav>

        <div className="reader-main">
        <p className="kicker">
          {part.number ? `Part ${part.number} \u00b7 ${part.name}` : part.name}
        </p>

        <h1 className="mt-3 font-serif text-[2.4rem] font-medium leading-[1.08] text-ink text-balance sm:text-[3rem]">
          {chapter.title}
        </h1>
        <SlateButton slug={chapter.slug} title={chapter.title} />

        {chapter.question && (
          <p className="mt-3 font-serif text-[1.3rem] italic leading-snug text-ink-3">{chapter.question}</p>
        )}

        <dl className="lesson-meta">
          <div>
            <dt>level</dt>
            <dd className="hidden md:block">
              <TierSwitch tier={tier} onChange={onTier} info={tierInfo} available={chapter.available} dedicated={chapter.dedicated} />
            </dd>
            <dd className="md:hidden">
              <TierMenu tier={tier} onChange={onTier} available={chapter.available} dedicated={chapter.dedicated} />
            </dd>
          </div>
          <div>
            <dt>chapter</dt>
            <dd>
              {nav.index} of {nav.count}
            </dd>
          </div>
          {body?.minutes ? (
            <div>
              <dt>time</dt>
              <dd>{body.minutes} min</dd>
            </div>
          ) : null}
          <div>
            <dt>status</dt>
            <dd>{readAt ? `read (${TIER_LABEL[readAt].toLowerCase()})` : "unread"}</dd>
          </div>
          {chapter.dedicated && (
            <div>
              <dt>written for</dt>
              <dd>
                <LevelTag levels={levels} />
              </dd>
            </div>
          )}
        </dl>

        {fallback && (
          <p
            role="note"
            className="mt-5 flex items-start gap-2 rounded-lg bg-chrome px-4 py-3 text-[13.5px] leading-snug text-ink-2 shadow-[inset_0_0_0_1px_var(--rule)]"
          >
            <span className="mt-[5px]">
              <TierDot tier={tier} />
            </span>
            <span>
              {writtenFor(levels)} It opens at the {LEVEL_NAME[tier]} level, and your reading level stays{" "}
              {LEVEL_NAME[preferred]}.
            </span>
          </p>
        )}

        {lessons.length > 0 && (
          <SharedBanner
            slug={chapter.slug}
            lessons={lessons}
            atTier={atTier}
            shared={core.filter((section) => shared.has(section.id)).length}
            deep={shared.size - core.filter((section) => shared.has(section.id)).length}
            total={core.length}
            level={levelLabel}
            onTier={onTier}
          />
        )}

        {body && lecture && (
          <LectureCard
            lecture={lecture}
            level={levelLabel}
            watching={watching}
            onWatch={() => setWatching(true)}
            present={`/slides/${chapter.slug}/${tier}`}
            slides={slideCount}
            teacher={teacherCount > 0 ? { to: presentTeacher, count: teacherCount } : null}
          />
        )}
        {body && advanced && (
          <AdvancedLectureCard lecture={advanced} watching={watchingAdvanced} onWatch={() => setWatchingAdvanced(true)} />
        )}
        {body && !lecture && LECTURE_TIERS.includes(tier) && (
          <p className="mt-5 flex items-center gap-2 text-[13px] text-ink-4">
            <SlidesIcon />
            The {levelLabel.toLowerCase()} lecture for this chapter isn't ready yet.
            {slideCount > 0 && (
              <Link to={`/slides/${chapter.slug}/${tier}`} className="text-accent underline decoration-1 underline-offset-[3px]">
                Present the {slideCount} slides
              </Link>
            )}
            {teacherCount > 0 && (
              <Link to={presentTeacher} className="text-accent underline decoration-1 underline-offset-[3px]">
                Present the {teacherCount} teacher slides
              </Link>
            )}
          </p>
        )}

        {chapter.builds_on && (
          <Thread direction="back" text={chapter.builds_on} to={chapter.prev} />
        )}

        {/* The reader's own highlights and notes, on the opening, the level's text, Going deeper, and the problems. */}
        <Annotator slug={chapter.slug} tier={tier}>
        {chapter.opening && (
          <div className="mt-8" data-track="opening">
            <Markdown variant="opening">{chapter.opening}</Markdown>
          </div>
        )}

        <div className="mt-10 flex flex-wrap items-baseline gap-x-3 gap-y-1 border-t border-rule-strong pt-3">
          <span className="flex items-center gap-2 text-[13px] font-semibold text-ink">
            <TierDot tier={tier} />
            {levelLabel}
          </span>
          {body && body.sources.length > 0 && (
            <span className="text-[13px] text-ink-3">Follows {body.sources.join(" · ")}</span>
          )}
        </div>

        {!body && (
          <div className="mt-8 rounded-lg bg-chrome px-5 py-6 text-center shadow-[inset_0_0_0_1px_var(--rule)]">
            <p className="text-[14px] text-ink-2">This chapter has no text at the {levelLabel.toLowerCase()} level yet.</p>
            <div className="mt-3 flex flex-wrap justify-center gap-2">
              {chapter.available.map((value) => (
                <button key={value} type="button" onClick={() => onTier(value)} className="btn btn-secondary">
                  <TierDot tier={value} />
                  Read at {TIER_LABEL[value].toLowerCase()} level
                </button>
              ))}
            </div>
          </div>
        )}

        {body && (
          <>
            <div className="mt-8">
              <Markdown margin>{body.body}</Markdown>
            </div>

            <CheckYourself questions={body.questions} />

            {body.deep && (
              <section aria-labelledby="deeper-title" className="mt-14 border-t-2 border-rule-strong pt-8">
                <p className="text-[12px] font-semibold uppercase tracking-[0.14em] text-tier">Beyond the core</p>
                <h2 id="deeper-title" className="mt-1 font-serif text-[1.7rem] font-semibold leading-tight text-ink">
                  Going deeper
                </h2>
                <p className="mt-1.5 text-[14px] leading-snug text-ink-3">
                  Derivations, further examples, and connections the {levelLabel.toLowerCase()} text had no room for.
                  {body.deep.minutes ? ` About ${body.deep.minutes} min.` : ""} The printed book leaves this part out.
                </p>
                <div className="mt-6">
                  <Markdown variant="deep" margin>{body.deep.body}</Markdown>
                </div>
                {body.deep.sources.length > 0 && (
                  <p className="mt-6 text-[12.5px] leading-relaxed text-ink-4">
                    Drawn from{" "}
                    {body.deep.sources.map((source, index) => (
                      <span key={source.title}>
                        {index > 0 && " · "}
                        {source.url ? (
                          <a href={source.url} target="_blank" rel="noreferrer" className="underline decoration-1 underline-offset-2 hover:text-ink-2">
                            {source.title}
                          </a>
                        ) : (
                          source.title
                        )}
                      </span>
                    ))}
                  </p>
                )}
              </section>
            )}

            {/* The header's Problems button lands here. */}
            <div id="problems" className="scroll-mt-14">
              <Problems problems={body.problems} slug={chapter.slug} tier={tier} />
              {practice.length > 0 && (
                <p className="mt-8 text-right">
                  <button type="button" onClick={toTop} className="btn btn-ghost text-[13px]!">
                    <span aria-hidden>↑</span> Back to the top
                  </button>
                </p>
              )}
            </div>

            <section className="mt-10 overflow-hidden rounded-xl border border-[color-mix(in_oklab,var(--accent)_35%,var(--rule))] bg-[color-mix(in_oklab,var(--accent)_7%,var(--raise))] p-5 sm:flex sm:items-center sm:justify-between sm:gap-6">
              <div>
                <p className="text-[12px] font-semibold uppercase tracking-[0.14em] text-accent">Put this chapter to work</p>
                <h2 className="mt-1 font-serif text-xl font-semibold tracking-tight text-ink">Solve two focused problems on StatGrind</h2>
                <p className="mt-1.5 max-w-2xl text-[14px] leading-snug text-ink-3">
                  The practice set opens already filtered to {chapter.title.toLowerCase()}, with executable Python tests and an interactive concept view.
                </p>
              </div>
              <a
                href={`https://stat-grind.vercel.app/problems?chapter=${encodeURIComponent(chapter.slug)}`}
                target="_blank"
                rel="noreferrer"
                className="btn btn-primary mt-4 shrink-0 sm:mt-0"
              >
                Practice this topic ↗
              </a>
            </section>

            <section className="mt-12 flex flex-col gap-4 rounded-xl border border-rule-strong bg-raise p-5 sm:flex-row sm:items-center sm:gap-6">
              <div className="min-w-0 flex-1">
                <p className={`text-[12.5px] font-semibold ${readAt ? "text-good" : "text-ink-3"}`}>
                  {readAt ? `Read at the ${TIER_LABEL[readAt].toLowerCase()} level` : "Finished this level?"}
                </p>
                <p className="mt-1 text-[14px] leading-snug text-ink-3">
                  {readAt
                    ? "The contents show it ticked. Climb a level to meet the same idea with less left out."
                    : "Mark it read, and the contents tick it in this level's colour."}
                </p>
              </div>
              <button
                type="button"
                onClick={() => onRead(chapter.slug, readAt ? null : tier)}
                className={`btn self-start sm:self-center ${readAt ? "btn-secondary" : "btn-primary"}`}
              >
                {readAt ? "Mark as unread" : "Mark as read"}
              </button>
            </section>
          </>
        )}
        </Annotator>

        {chapter.leads_to && (
          <Thread direction="forward" text={chapter.leads_to} to={chapter.next} />
        )}

        <nav aria-label="Other chapters" className="mt-12 grid grid-cols-2 gap-3 border-t border-rule pt-6">
          {nav.prev ? (
            <Link
              to={`/book/${nav.prev.slug}`}
              className="group rounded-lg px-3 py-2.5 transition-colors hover:bg-[color-mix(in_oklab,var(--ink)_4%,transparent)]"
            >
              <span className="block text-[12px] text-ink-4">← Previous</span>
              <span className="mt-0.5 block text-[14px] font-medium leading-snug text-ink-2 group-hover:text-accent">
                {nav.prev.title}
              </span>
            </Link>
          ) : (
            <span />
          )}
          {nav.next ? (
            <Link
              to={`/book/${nav.next.slug}`}
              className="group rounded-lg px-3 py-2.5 text-right transition-colors hover:bg-[color-mix(in_oklab,var(--ink)_4%,transparent)]"
            >
              <span className="block text-[12px] text-ink-4">Next →</span>
              <span className="mt-0.5 block text-[14px] font-medium leading-snug text-ink-2 group-hover:text-accent">
                {nav.next.title}
              </span>
            </Link>
          ) : (
            <span />
          )}
        </nav>
        </div>
        <div className="reader-margin-spacer" aria-hidden />
      </div>
    </article>
  );
}

/**
 * What a student's teachers shared from this chapter, with the way back to
 * it in My course. At another level than the lesson's, it offers to switch.
 */
function SharedBanner({
  slug,
  lessons,
  atTier,
  shared,
  deep,
  total,
  level,
  onTier,
}: {
  slug: string;
  lessons: StudentLesson[];
  atTier: StudentLesson[];
  shared: number;
  deep: number;
  total: number;
  level: string;
  onTier: (tier: Tier) => void;
}) {
  const lesson = atTier[0] ?? lessons[0];
  const where = [...new Set(lessons.map((entry) => entry.class_name ?? "a lesson shared with you"))].join(", ");
  return (
    <aside className="mt-6 flex flex-col gap-3 rounded-xl border border-[color-mix(in_oklab,var(--accent)_35%,var(--rule))] bg-[color-mix(in_oklab,var(--accent)_6%,var(--raise))] p-4 sm:flex-row sm:items-center">
      <div className="min-w-0 flex-1">
        <p className="text-[13.5px] font-semibold text-ink">In your course, from {where}</p>
        <p className="mt-0.5 text-[13px] leading-snug text-ink-3">
          {atTier.length > 0
            ? `Your teacher shared ${shared} of the ${total} sections at the ${level.toLowerCase()} level${
                deep > 0 ? `, and ${deep} from Going deeper` : ""
              }. A blue rule marks them.`
            : `Your teacher shared this chapter at the ${LEVEL_NAME[lesson.tier]} level.`}
        </p>
      </div>
      <div className="flex shrink-0 flex-wrap gap-2">
        {atTier.length === 0 && (
          <button type="button" className="btn btn-secondary min-h-9!" onClick={() => onTier(lesson.tier)}>
            <TierDot tier={lesson.tier} />
            Read at that level
          </button>
        )}
        <Link to={`/course/${slug}?lesson=${lesson.id}`} className="btn btn-primary min-h-9!">
          Open in My course
        </Link>
      </div>
    </aside>
  );
}

/**
 * One end of the thread running through the book.
 *
 * Every chapter names the question it inherited and the question it hands on.
 * Showing both, in the same place on every chapter and at every tier, is what
 * keeps the chapters reading as one argument. The thread runs through the
 * whole book in order, so its links name the chapters on either side at any
 * level, where the links at the foot of the page stay on the reader's level.
 */
function Thread({
  direction,
  text,
  to,
}: {
  direction: "back" | "forward";
  text: string;
  to: { slug: string; title: string } | null;
}) {
  const back = direction === "back";
  return (
    <aside
      className={`rounded-lg bg-chrome px-5 py-4 shadow-[inset_0_0_0_1px_var(--rule)] ${back ? "mt-7" : "mt-12"}`}
    >
      <p className="text-[13px] font-semibold text-ink">
        {back ? "Where you have come from" : "Where this goes next"}
      </p>
      <p className="mt-1.5 text-[14.5px] leading-snug text-ink-2">{text}</p>
      {to && (
        <p className="mt-3 border-t border-rule pt-3 text-[13px] text-ink-3">
          {back ? "Picks up from " : "Continues in "}
          <Link to={`/book/${to.slug}`} className="text-accent underline decoration-1 underline-offset-[3px]">
            {to.title}
          </Link>
          .
        </p>
      )}
    </aside>
  );
}

/** The level control on a narrow screen, where four buttons do not fit. */
function TierMenu({
  tier,
  onChange,
  available,
  dedicated = false,
}: {
  tier: Tier;
  onChange: (tier: Tier) => void;
  available: Tier[];
  /** True for a topic written at some levels only. */
  dedicated?: boolean;
}) {
  const [open, setOpen] = useState(false);
  const box = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!open) return;
    function onPointer(event: PointerEvent) {
      if (!box.current?.contains(event.target as Node)) setOpen(false);
    }
    window.addEventListener("pointerdown", onPointer);
    return () => window.removeEventListener("pointerdown", onPointer);
  }, [open]);

  return (
    <div ref={box} className="relative md:hidden">
      <button
        type="button"
        onClick={() => setOpen((v) => !v)}
        aria-expanded={open}
        aria-haspopup="menu"
        aria-label={`Reading level: ${TIER_LABEL[tier]}`}
        className="flex min-h-9 items-center gap-1.5 rounded-md px-2 text-[13px] font-medium text-ink-2 shadow-[inset_0_0_0_1px_var(--rule-strong)]"
      >
        <TierDot tier={tier} />
        {TIER_LABEL[tier]}
        <Chevron open={open} />
      </button>
      {open && (
        <div role="menu" className="menu fade-in absolute right-0 top-[calc(100%+6px)] z-30 w-48">
          <p className="px-2.5 pb-1 pt-1.5 text-[11.5px] font-medium text-ink-3">Reading level</p>
          {TIERS.map((value) => {
            const missing = !available.includes(value);
            return (
              <button
                key={value}
                type="button"
                role="menuitemradio"
                aria-checked={value === tier}
                disabled={missing}
                onClick={() => {
                  onChange(value);
                  setOpen(false);
                }}
                className={`menu-item ${missing ? "opacity-40" : ""}`}
              >
                <TierDot tier={value} dim={value !== tier} />
                <span className="flex-1">{TIER_LABEL[value]}</span>
                {missing && dedicated && <span className="text-[11.5px] text-ink-4">Not at this level</span>}
                {value === tier && <span className="text-accent" aria-hidden>✓</span>}
              </button>
            );
          })}
        </div>
      )}
    </div>
  );
}

function Chevron({ open }: { open: boolean }) {
  return (
    <svg
      width="12"
      height="12"
      viewBox="0 0 12 12"
      aria-hidden
      className={`shrink-0 text-ink-4 transition-transform ${open ? "rotate-180" : ""}`}
    >
      <path d="M3 4.5 6 7.5 9 4.5" stroke="currentColor" strokeWidth="1.4" fill="none" strokeLinecap="round" />
    </svg>
  );
}

function Tick() {
  return (
    <svg width="11" height="11" viewBox="0 0 10 10" aria-label="Read">
      <path d="M2 5.2 4.1 7.3 8 3" stroke="currentColor" strokeWidth="1.6" fill="none" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

/**
 * The lecture for the reader's level: a poster with its length and number of
 * sections until the reader asks to watch, then the player. It sits above
 * the text, so a reader can watch first or skip straight to reading.
 */
function LectureCard({
  lecture,
  level,
  watching,
  onWatch,
  present,
  slides,
  teacher,
}: {
  lecture: Lecture;
  level: string;
  watching: boolean;
  onWatch: () => void;
  present: string;
  /** How many student slides the level has: the lecture's frames. */
  slides: number;
  /** For a teacher, where to present the teacher slides and how many there are. Null for anyone else. */
  teacher: { to: string; count: number } | null;
}) {
  if (watching) {
    return (
      <div id="lecture" className="mt-6 scroll-mt-16">
        <LecturePlayer lecture={lecture} autoPlay />
        <p className="mt-2 flex flex-wrap items-center gap-x-3 text-[12.5px] text-ink-3">
          <span>
            The {level.toLowerCase()} lecture, with captions. The text below covers the same ground in full.
          </span>
          {slides > 0 && (
            <Link to={present} className="text-accent underline decoration-1 underline-offset-[3px]">
              Present the slides
            </Link>
          )}
          {teacher && (
            <Link to={teacher.to} className="text-accent underline decoration-1 underline-offset-[3px]">
              Present the teacher slides
            </Link>
          )}
        </p>
      </div>
    );
  }
  return (
    <div id="lecture" className="mt-6 flex scroll-mt-16 items-center gap-4 rounded-xl bg-raise p-3 shadow-[inset_0_0_0_1px_var(--rule-strong)]">
      <button
        type="button"
        onClick={onWatch}
        className="group relative aspect-video w-32 shrink-0 overflow-hidden rounded-lg bg-black sm:w-44"
        aria-label={`Watch the ${level.toLowerCase()} lecture`}
      >
        {lecture.video.poster && (
          <img src={lecture.video.poster} alt="" loading="lazy" className="h-full w-full object-cover opacity-90 transition-opacity group-hover:opacity-100" />
        )}
        <span className="absolute inset-0 flex items-center justify-center">
          <span className="flex size-9 items-center justify-center rounded-full bg-white/90 text-black shadow-md">
            <svg width="14" height="14" viewBox="0 0 14 14" aria-hidden>
              <path d="M4 2.5v9l7.5-4.5z" fill="currentColor" />
            </svg>
          </span>
        </span>
      </button>
      <div className="min-w-0 flex-1">
        <p className="text-[14px] font-semibold text-ink">Watch the lecture</p>
        <p className="mt-0.5 flex items-center gap-1.5 text-[12.5px] text-ink-3">
          <TierDot tier={lecture.tier} />
          {level} · {minutes(lecture.video.duration)} · captions{slides > 0 ? ` · ${slides} slides` : ""}
        </p>
        <div className="mt-2 flex flex-wrap gap-2">
          <button type="button" onClick={onWatch} className="btn btn-primary min-h-8!">
            Watch
          </button>
          {slides > 0 && (
            <Link to={present} className="btn btn-ghost min-h-8! shadow-[inset_0_0_0_1px_var(--rule-strong)]">
              <SlidesIcon />
              Slides
            </Link>
          )}
          {teacher && (
            <Link
              to={teacher.to}
              title={`${teacher.count} teacher slides, with speaker notes. Only teachers can open them.`}
              className="btn btn-ghost min-h-8! shadow-[inset_0_0_0_1px_var(--rule-strong)]"
            >
              <SlidesIcon />
              Teacher slides
            </Link>
          )}
        </div>
      </div>
    </div>
  );
}

/**
 * The chapter's advanced undergraduate lecture: a longer video that picks up
 * where the undergraduate lecture stops and stops short of the postgraduate
 * one. It sits under the level's own lecture, as a poster until the reader
 * asks to watch.
 */
function AdvancedLectureCard({ lecture, watching, onWatch }: { lecture: Lecture; watching: boolean; onWatch: () => void }) {
  if (watching) {
    return (
      <div id="advanced-lecture" className="mt-6 scroll-mt-16">
        <LecturePlayer lecture={lecture} autoPlay />
        <p className="mt-2 text-[12.5px] text-ink-3">
          The advanced undergraduate lecture, with captions. It opens with a recap of the other lectures, then covers new
          ground.
        </p>
      </div>
    );
  }
  return (
    <div
      id="advanced-lecture"
      className="mt-3 flex scroll-mt-16 items-center gap-4 rounded-xl bg-raise p-3 shadow-[inset_0_0_0_1px_var(--rule-strong)]"
    >
      <button
        type="button"
        onClick={onWatch}
        className="group relative aspect-video w-32 shrink-0 overflow-hidden rounded-lg bg-black sm:w-44"
        aria-label="Watch the advanced undergraduate lecture"
      >
        {lecture.video.poster && (
          <img src={lecture.video.poster} alt="" loading="lazy" className="h-full w-full object-cover opacity-90 transition-opacity group-hover:opacity-100" />
        )}
        <span className="absolute inset-0 flex items-center justify-center">
          <span className="flex size-9 items-center justify-center rounded-full bg-white/90 text-black shadow-md">
            <svg width="14" height="14" viewBox="0 0 14 14" aria-hidden>
              <path d="M4 2.5v9l7.5-4.5z" fill="currentColor" />
            </svg>
          </span>
        </span>
      </button>
      <div className="min-w-0 flex-1">
        <p className="text-[14px] font-semibold text-ink">Go further: the advanced lecture</p>
        <p className="mt-0.5 text-[12.5px] text-ink-3">
          Advanced undergraduate · {minutes(lecture.video.duration)} · captions · new material beyond the other lectures
        </p>
        <div className="mt-2 flex flex-wrap gap-2">
          <button type="button" onClick={onWatch} className="btn btn-primary min-h-8!">
            Watch
          </button>
        </div>
      </div>
    </div>
  );
}

/** A projector screen, the mark for slides across the site. */
function ProblemsIcon() {
  return (
    <svg width="14" height="14" viewBox="0 0 16 16" fill="none" aria-hidden>
      <rect x="2.75" y="1.75" width="10.5" height="12.5" rx="1.6" stroke="currentColor" strokeWidth="1.3" />
      <path d="M5.5 5.5h5M5.5 8h5M5.5 10.5h3" stroke="currentColor" strokeWidth="1.3" strokeLinecap="round" />
    </svg>
  );
}

function SlidesIcon() {
  return (
    <svg width="14" height="14" viewBox="0 0 16 16" fill="none" aria-hidden>
      <rect x="1.75" y="2.25" width="12.5" height="8.5" rx="1.5" stroke="currentColor" strokeWidth="1.3" />
      <path d="M8 10.75v2.5M5.5 13.75h5" stroke="currentColor" strokeWidth="1.3" strokeLinecap="round" />
    </svg>
  );
}

function FocusIcon() {
  return (
    <svg width="14" height="14" viewBox="0 0 14 14" fill="none" aria-hidden>
      <path d="M1.5 4.5v-3h3M9.5 1.5h3v3M12.5 9.5v3h-3M4.5 12.5h-3v-3" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" />
      <circle cx="7" cy="7" r="1.8" fill="currentColor" />
    </svg>
  );
}
