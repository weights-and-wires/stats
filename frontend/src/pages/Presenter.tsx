import { useCallback, useEffect, useRef, useState, type MouseEvent, type ReactNode } from "react";
import { Link, Navigate, useNavigate, useParams, useSearchParams } from "react-router-dom";

import Markdown from "../components/Markdown";
import SlideFrame from "../components/SlideFrame";
import SlideSetSwitch, { useSlideSet } from "../components/SlideSetSwitch";
import { TIER_LABEL, TierDot } from "../components/TierSwitch";
import { Failure, Loading, useLoad } from "../components/teach/kit";
import Segment from "../components/teach/present/Segment";
import { api, TIERS, type Deck, type Slide, type SlideSet, type Tier } from "../lib/api";
import { useAuth } from "../lib/auth";

type Source = "chapter" | "teacher" | "student";

/** True when a key press belongs to a field rather than to the deck. */
function typing(target: EventTarget | null): boolean {
  const node = target as HTMLElement | null;
  return !!node && (node.isContentEditable || ["INPUT", "TEXTAREA", "SELECT"].includes(node.tagName));
}

/** The slide number in the address, counted from 1, so a reload stays put. */
function slideFromHash(): number {
  const n = Number(window.location.hash.slice(1));
  return Number.isInteger(n) && n > 0 ? n - 1 : 0;
}

/**
 * A deck on a full-window stage.
 *
 * The same presenter plays a chapter's slides at one level, a lesson's deck
 * for the teacher who planned it, and the same lesson's deck for a student.
 * The server decides which slides each of them gets; this only plays them.
 *
 * Each level has two sets of slides. The student slides are the lecture's
 * frames: each is the final frame of one section of the lecture video, and
 * its notes are the narration. Everyone gets them, and a chapter's deck
 * opens on them. The teacher slides are the authored deck, Markdown with
 * mathematics and speaker notes, and only a teacher gets them. A teacher
 * switches between the two in the header, and a teacher's lesson opens on
 * the teacher slides. A teacher's own slides are in both sets. **V** plays
 * the stretch of the lecture video any slide names, in place.
 */
export default function Presenter({ source }: { source: Source }) {
  const { user, loading } = useAuth();
  const { id = "" } = useParams();
  // The server would serve a student their own deck on the teacher's route
  // too, so send them to the route that is theirs.
  if (source === "teacher" && !loading && user?.role === "student") {
    return <Navigate to={`/learn/lessons/${id}/slides`} replace />;
  }
  // Wait for the sign-in check, so a teacher's deck opens on the set they
  // chose rather than loading the student set first.
  if (loading) {
    return (
      <div className="flex h-full flex-col bg-canvas">
        <Loading label="Loading the slides…" />
      </div>
    );
  }
  // Only a teacher may switch to the teacher slides. A student's own lesson
  // deck is always the student set.
  return <Loader source={source} teacher={user?.role === "teacher" && source !== "student"} />;
}

function Loader({ source, teacher }: { source: Source; teacher: boolean }) {
  const { slug = "", tier: tierParam = "", id = "" } = useParams();
  const navigate = useNavigate();
  const tier = (TIERS as readonly string[]).includes(tierParam) ? (tierParam as Tier) : "undergrad";
  // A chapter's deck opens on the student slides, and a teacher's lesson on
  // the teacher slides.
  const [params, setParams] = useSearchParams();
  const [set, setSet] = useSlideSet(
    source === "chapter" ? "chapter" : "lesson",
    source === "chapter" ? "student" : "teacher",
    teacher,
    params.get("set"),
  );

  const deck = useLoad<Deck>(
    () => (source === "chapter" ? api.slides(slug, tier, set) : api.lessonSlides(id, teacher ? set : "student")),
    [source, slug, tier, id, set, teacher],
  );
  // The slide number in the address belongs to the set the deck opened on.
  const [switched, setSwitched] = useState(false);
  const switcher = teacher ? (
    <SlideSetSwitch
      value={set}
      onChange={(next) => {
        setSwitched(true);
        setSet(next);
        // A set the link asked for gives way to the teacher's own choice.
        if (params.has("set")) {
          const copy = new URLSearchParams(params);
          copy.delete("set");
          setParams(copy, { replace: true });
        }
      }}
    />
  ) : null;

  const report = useSeenReporter(source === "student" ? Number(id) : null);

  const exitTo = source === "chapter" ? `/book/${slug}` : source === "teacher" ? `/teach/lessons/${id}` : `/learn/lessons/${id}`;

  const exit = useCallback(() => {
    // Go back if the deck was opened from inside the site, so the teacher
    // lands on the row they came from. React Router counts its own entries.
    const index = (window.history.state as { idx?: number } | null)?.idx ?? 0;
    if (index > 0) navigate(-1);
    else navigate(exitTo);
  }, [navigate, exitTo]);

  if (deck.error && !deck.data) {
    return (
      <div className="flex h-full flex-col bg-canvas">
        <Failure error={deck.error} onRetry={deck.reload} />
      </div>
    );
  }
  if (!deck.data || (teacher && deck.data.set !== set)) {
    return (
      <div className="flex h-full flex-col bg-canvas">
        <Loading label="Loading the slides…" />
      </div>
    );
  }
  if (deck.data.slides.length === 0) {
    return <NoSlides deck={deck.data} onExit={exit} lesson={source !== "chapter"} switcher={switcher} />;
  }
  // Speaker notes carry the answers and a teacher's own notes, so a student
  // watching the deck on their own doesn't get them. A new set starts again
  // from its first slide.
  return (
    <Stage
      key={deck.data.set}
      deck={deck.data}
      onExit={exit}
      withNotes={source !== "student"}
      onSeen={report}
      switcher={switcher}
      fromHash={!switched}
    />
  );
}

/**
 * Tells the server the furthest slide a student has reached in their lesson,
 * so the teacher sees how far through the deck they got. It sends only a new
 * furthest slide, and waits a moment so a run of key presses sends one call.
 */
function useSeenReporter(lessonId: number | null): ((seen: number) => void) | undefined {
  const furthest = useRef(0);
  const pending = useRef(0);
  const timer = useRef<number | undefined>(undefined);

  useEffect(() => {
    furthest.current = 0;
    pending.current = 0;
    return () => {
      window.clearTimeout(timer.current);
      // Send what's left when the student leaves the deck mid-wait.
      if (lessonId && pending.current > furthest.current) {
        void api.slidesSeen(lessonId, pending.current).catch(() => undefined);
      }
    };
  }, [lessonId]);

  const report = useCallback(
    (seen: number) => {
      if (!lessonId || !Number.isInteger(lessonId) || seen <= Math.max(furthest.current, pending.current)) return;
      pending.current = seen;
      window.clearTimeout(timer.current);
      timer.current = window.setTimeout(() => {
        const value = pending.current;
        if (value <= furthest.current) return;
        furthest.current = value;
        void api.slidesSeen(lessonId, value).catch(() => {
          // Let the next slide try again.
          if (furthest.current === value) furthest.current = value - 1;
        });
      }, 800);
    },
    [lessonId],
  );

  return lessonId ? report : undefined;
}

function Stage({
  deck,
  onExit,
  withNotes,
  onSeen,
  switcher,
  fromHash,
}: {
  deck: Deck;
  onExit: () => void;
  withNotes: boolean;
  /** Called with the 1-based number of each slide shown. */
  onSeen?: (seen: number) => void;
  /** The teacher's switch between the student and teacher slides, or null. */
  switcher: ReactNode;
  /** Open on the slide the address names; otherwise on the first. */
  fromHash: boolean;
}) {
  const slides = deck.slides;
  const [index, setIndex] = useState(() => (fromHash ? Math.min(slideFromHash(), Math.max(0, slides.length - 1)) : 0));
  const [notes, setNotes] = useState(false);
  const [full, setFull] = useState(false);
  const [playing, setPlaying] = useState(false);
  // Blackout hides the slide so the room looks at the teacher, not the screen.
  const [black, setBlack] = useState(false);
  const root = useRef<HTMLDivElement>(null);
  const frame = useRef<HTMLDivElement>(null);

  const last = slides.length - 1;
  const go = useCallback((to: number) => setIndex(Math.max(0, Math.min(last, to))), [last]);

  useEffect(() => {
    window.history.replaceState(window.history.state, "", `${window.location.pathname}${window.location.search}#${index + 1}`);
    frame.current?.scrollTo({ top: 0 });
    setPlaying(false);
  }, [index]);

  // Lecture slides are pictures. Fetch and decode the neighbours' pictures
  // ahead of time, so paging quickly doesn't show a black frame while the
  // next one loads. The map holds each image so the browser keeps it.
  const preloaded = useRef(new Map<string, HTMLImageElement>());
  useEffect(() => {
    for (const at of [index - 1, index + 1, index + 2]) {
      const src = slides[at]?.kind === "lecture" ? slides[at]?.image : null;
      if (!src || preloaded.current.has(src)) continue;
      const image = new Image();
      image.src = src;
      void image.decode().catch(() => undefined);
      preloaded.current.set(src, image);
    }
  }, [index, slides]);

  const current = slides[index];
  const canPlay = !!deck.lecture && !!current && current.start !== null && current.end !== null;
  const togglePlay = useCallback(() => {
    if (canPlay) setPlaying((v) => !v);
  }, [canPlay]);

  useEffect(() => {
    if (slides.length > 0) onSeen?.(index + 1);
  }, [index, slides.length, onSeen]);

  useEffect(() => {
    const onChange = () => setFull(!!document.fullscreenElement);
    document.addEventListener("fullscreenchange", onChange);
    return () => document.removeEventListener("fullscreenchange", onChange);
  }, []);

  const toggleFull = useCallback(() => {
    if (document.fullscreenElement) void document.exitFullscreen().catch(() => undefined);
    else void root.current?.requestFullscreen?.().catch(() => undefined);
  }, []);

  useEffect(() => {
    function onKey(event: KeyboardEvent) {
      if (event.metaKey || event.ctrlKey || event.altKey || typing(event.target)) return;
      if (black && event.key !== "b" && event.key !== "B" && event.key !== ".") {
        // Any key first lifts the blackout, and does nothing else.
        event.preventDefault();
        setBlack(false);
        return;
      }
      switch (event.key) {
        case "ArrowRight":
        case "ArrowDown":
        case "PageDown":
        case " ":
          event.preventDefault();
          go(index + (event.shiftKey && event.key === " " ? -1 : 1));
          break;
        case "ArrowLeft":
        case "ArrowUp":
        case "PageUp":
        case "Backspace":
          event.preventDefault();
          go(index - 1);
          break;
        case "Home":
          event.preventDefault();
          go(0);
          break;
        case "End":
          event.preventDefault();
          go(last);
          break;
        case "n":
        case "N":
          if (withNotes) setNotes((v) => !v);
          break;
        case "f":
        case "F":
          toggleFull();
          break;
        case "v":
        case "V":
          event.preventDefault();
          togglePlay();
          break;
        case "b":
        case "B":
        case ".":
          setBlack((v) => !v);
          break;
        case "Escape":
          // Escape first stops a playing segment. In full screen the browser
          // takes Escape to leave it; out of it, Escape leaves the deck.
          if (playing) setPlaying(false);
          else if (!document.fullscreenElement) onExit();
          break;
      }
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [black, go, index, last, onExit, playing, toggleFull, togglePlay, withNotes]);

  // A click on the slide moves on, and a click on its left quarter goes back,
  // unless the click was meant for a link, a control, or a demo, or ended a
  // text selection.
  function onStageClick(event: MouseEvent<HTMLDivElement>) {
    const target = event.target as HTMLElement;
    if (target.closest("a, button, input, select, textarea, label, summary, video, figure.demo, .codeblock")) return;
    if (window.getSelection()?.toString()) return;
    const box = event.currentTarget.getBoundingClientRect();
    go(event.clientX < box.left + box.width / 4 ? index - 1 : index + 1);
  }

  const slide: Slide | undefined = slides[index];
  const next = slides[index + 1];
  const progress = slides.length > 1 ? index / last : 1;

  return (
    <div ref={root} className="presenter flex h-full flex-col bg-canvas" data-tier={deck.tier}>
      <header className="flex h-12 shrink-0 items-center gap-1 border-b border-rule bg-chrome px-2 lg:h-11">
        <button type="button" onClick={onExit} className="icon-btn" aria-label="Exit the slides" title="Exit (Esc)">
          <svg width="14" height="14" viewBox="0 0 14 14" aria-hidden>
            <path d="M3.5 3.5l7 7M10.5 3.5l-7 7" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" />
          </svg>
        </button>
        <p className="ml-1 min-w-0 flex-1 truncate text-[13px] font-medium text-ink-2">
          {deck.lesson_title || deck.title}
          {deck.lesson_title && deck.lesson_title !== deck.title && (
            <span className="hidden font-normal text-ink-3 sm:inline"> · {deck.title}</span>
          )}
        </p>
        {switcher}
        <span className="mx-2 hidden items-center gap-1.5 text-[12.5px] text-ink-3 sm:flex">
          <TierDot tier={deck.tier} />
          {TIER_LABEL[deck.tier] ?? deck.tier}
        </span>
        {deck.lecture && (
          <button
            type="button"
            onClick={togglePlay}
            disabled={!canPlay}
            aria-pressed={playing}
            title={canPlay ? "Play this slide's part of the lecture (V)" : "This slide has no video"}
            className="btn btn-ghost min-h-8! px-2!"
          >
            <PlayIcon playing={playing} />
            <span className="hidden sm:inline">{playing ? "Stop" : "Play"}</span>
          </button>
        )}
        {withNotes && (
          <button
            type="button"
            onClick={() => setNotes((v) => !v)}
            aria-pressed={notes}
            title="Speaker notes (N)"
            className="btn btn-ghost min-h-8! px-2!"
          >
            Notes
          </button>
        )}
        {withNotes && deck.lesson_id !== undefined && (
          <Link
            to={`/teach/present/${deck.lesson_id}`}
            title="Present the whole lesson: slides, sections, and problems"
            className="btn btn-ghost min-h-8! px-2!"
          >
            <span className="hidden sm:inline">Present mode</span>
            <span className="sm:hidden">Full</span>
          </Link>
        )}
        <button
          type="button"
          onClick={toggleFull}
          aria-pressed={full}
          aria-label={full ? "Leave full screen" : "Full screen"}
          title="Full screen (F)"
          className="icon-btn"
        >
          <FullIcon full={full} />
        </button>
      </header>
      <div className="h-0.5 shrink-0" aria-hidden>
        <div className="h-full origin-left bg-tier transition-transform duration-150 ease-out" style={{ transform: `scaleX(${progress})` }} />
      </div>

      <div className={`flex min-h-0 flex-1 ${notes ? "flex-col lg:flex-row" : "flex-col"}`}>
        <div className="presenter-well min-h-0 flex-1 p-3 sm:p-6">
          {slides.length === 0 ? (
            <div className="flex h-full items-center justify-center text-center text-[14px] text-ink-3">
              This deck has no slides.
            </div>
          ) : (
            <div
              className="slide-stage cursor-pointer select-text"
              onClick={onStageClick}
              role="group"
              aria-roledescription="slide"
              aria-label={`Slide ${index + 1} of ${slides.length}`}
            >
              {slide && playing && deck.lecture && slide.start !== null && slide.end !== null ? (
                <Segment
                  key={`${slide.id}-video`}
                  src={deck.lecture.video.src}
                  captions={deck.lecture.captions}
                  poster={slide.image}
                  start={slide.start}
                  end={slide.end}
                  onDone={() => setPlaying(false)}
                />
              ) : (
                slide && <SlideView key={slide.id} slide={slide} tier={deck.tier} frame={frame} />
              )}
            </div>
          )}
        </div>

        {notes && (
          <aside
            aria-label="Speaker notes"
            className="max-h-[42%] shrink-0 overflow-y-auto overscroll-contain border-t border-rule bg-chrome px-5 py-4 lg:max-h-none lg:w-[26rem] lg:border-l lg:border-t-0"
          >
            <p className="text-[12px] font-semibold text-ink-3">
              {slide && slide.kind === "lecture" ? "Narration" : "Speaker notes"}
            </p>
            <div className="slide-notes mt-2 text-[14.5px] leading-relaxed text-ink-2">
              {slide?.notes?.trim() ? (
                <Markdown variant="plain">{slide.notes}</Markdown>
              ) : (
                <p className="text-[13px] text-ink-4">No notes for this slide.</p>
              )}
            </div>
            {deck.teacher_notes?.trim() && (
              <div className="mt-4 border-t border-rule pt-3">
                <p className="text-[12px] font-semibold text-ink-3">Your notes for this lesson</p>
                <div className="slide-notes mt-2 text-[14px] leading-relaxed text-ink-2">
                  <Markdown variant="plain">{deck.teacher_notes}</Markdown>
                </div>
              </div>
            )}
            {next && (
              <p className="mt-4 border-t border-rule pt-3 text-[12.5px] text-ink-3">
                Next:{" "}
                <span className="text-ink-2">
                  <Markdown variant="inline">{next.title}</Markdown>
                </span>
              </p>
            )}
          </aside>
        )}
      </div>

      {black && (
        <button
          type="button"
          onClick={() => setBlack(false)}
          aria-label="End the blackout"
          className="fixed inset-0 z-50 cursor-default bg-black"
        />
      )}

      <footer className="flex h-12 shrink-0 items-center gap-2 border-t border-rule bg-chrome px-2 lg:h-11">
        <button type="button" onClick={() => go(index - 1)} disabled={index === 0} className="btn btn-ghost">
          <span aria-hidden>←</span> Previous
        </button>
        <p className="flex-1 text-center text-[12.5px] tabular-nums text-ink-3" aria-live="polite">
          {slides.length ? `${index + 1} / ${slides.length}` : "0 / 0"}
        </p>
        <span className="hidden text-[11.5px] text-ink-4 lg:inline">
          <span className="kbd">←</span> <span className="kbd">→</span> move ·{" "}
          {withNotes && (
            <>
              <span className="kbd">N</span> notes ·{" "}
            </>
          )}
          {deck.lecture && (
            <>
              <span className="kbd">V</span> play ·{" "}
            </>
          )}
          <span className="kbd">B</span> blackout · <span className="kbd">F</span> full screen
        </span>
        <button type="button" onClick={() => go(index + 1)} disabled={index >= last} className="btn btn-ghost">
          Next <span aria-hidden>→</span>
        </button>
      </footer>
    </div>
  );
}

function SlideView({ slide, tier, frame }: { slide: Slide; tier: Tier; frame: React.RefObject<HTMLDivElement | null> }) {
  // A lecture slide is a picture of the video's settled frame, so it is shown
  // whole, letterboxed, rather than laid out as text.
  if (slide.kind === "lecture" && slide.image) {
    return (
      <div ref={frame} className="fade-in absolute inset-0 bg-black">
        <img src={slide.image} alt={slide.title} className="h-full w-full object-contain" draggable={false} />
      </div>
    );
  }
  return <SlideFrame slide={slide} tier={tier} frame={frame} />;
}

const SET_NOUN: Record<SlideSet, string> = { student: "student slides", teacher: "teacher slides" };

/** The honest empty state: a tier with no slides yet, or a lesson with no slides. */
function NoSlides({ deck, onExit, lesson, switcher }: { deck: Deck; onExit: () => void; lesson: boolean; switcher: ReactNode }) {
  const level = (TIER_LABEL[deck.tier] ?? deck.tier).toLowerCase();
  // Only a teacher sees which set is empty; anyone else only has the one.
  const which = switcher ? SET_NOUN[deck.set] : "slides";
  return (
    <div className="flex h-full flex-col items-center justify-center gap-4 bg-canvas p-8 text-center" data-tier={deck.tier}>
      {switcher}
      <p className="font-serif text-xl text-ink">{deck.lesson_title || deck.title}</p>
      <p className="max-w-md text-[14px] leading-snug text-ink-3">
        {deck.tier === "research"
          ? "The research level has no slides."
          : lesson
            ? `This lesson has no ${which} yet. The ${level} ${which} for this chapter aren't ready, and no slides of your own have been added.`
            : `The ${level} ${which} for this chapter aren't ready yet.`}
      </p>
      <button type="button" onClick={onExit} className="btn btn-secondary">
        Go back
      </button>
    </div>
  );
}

function PlayIcon({ playing }: { playing: boolean }) {
  return (
    <svg width="13" height="13" viewBox="0 0 14 14" aria-hidden>
      {playing ? <rect x="3" y="3" width="8" height="8" rx="1" fill="currentColor" /> : <path d="M4 2.5v9l7.5-4.5z" fill="currentColor" />}
    </svg>
  );
}

function FullIcon({ full }: { full: boolean }) {
  return (
    <svg width="14" height="14" viewBox="0 0 14 14" fill="none" aria-hidden>
      {full ? (
        <path d="M5 1.5v3.5H1.5M9 1.5v3.5h3.5M12.5 9H9v3.5M1.5 9H5v3.5" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round" />
      ) : (
        <path d="M1.5 4.5v-3h3M9.5 1.5h3v3M12.5 9.5v3h-3M4.5 12.5h-3v-3" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round" />
      )}
    </svg>
  );
}
