/**
 * Present mode: a lesson's whole selection, full screen, for teaching from a
 * projector. It walks the tier's slides (any slide that names a stretch of
 * the lecture video can play it in place), the chosen sections at projector
 * size, the problems with their hint, answer, and working revealed on a key
 * press, and the teacher's own slides.
 *
 * It opens on the teacher slides, the authored deck with speaker notes, and
 * the teacher can switch to the student slides, the lecture's frames that
 * students get. `?set=` carries the choice to the notes window, and the
 * stage tells an open notes window when it changes.
 *
 * The teacher gets speaker notes in a panel or in a second window, an
 * overview of every item, a timer, and a blackout. `?view=notes` is the
 * notes window, which follows the stage and can drive it, over a
 * BroadcastChannel.
 */

import { useCallback, useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import { Link, useNavigate, useParams, useSearchParams } from "react-router-dom";

import Markdown from "../../../components/Markdown";
import SlideFrame from "../../../components/SlideFrame";
import SlideSetSwitch, { useSlideSet } from "../../../components/SlideSetSwitch";
import { STYLE_LABEL } from "../../../components/Problems";
import { TIER_LABEL, TierDot } from "../../../components/TierSwitch";
import { ProblemChips } from "../../../components/teach/ProblemChips";
import { SlideThumb } from "../../../components/teach/editor/Outline";
import { Failure, Loading, RequireRole, formatDate, loadTeachChapter, useLoad } from "../../../components/teach/kit";
import Segment from "../../../components/teach/present/Segment";
import { api, teachApi, type Chapter, type Deck, type SlideSet, type TeachLesson } from "../../../lib/api";
import {
  KIND_LABEL,
  channelName,
  clockText,
  followItem,
  itemNotes,
  presentItems,
  timerMs,
  type PresentItem,
  type PresentMessage,
  type TimerState,
} from "./present";

type Part = "hint" | "answer" | "solution";
const LETTERS = "ABCDEFGHIJ";

function typing(target: EventTarget | null): boolean {
  const node = target as HTMLElement | null;
  return !!node && (node.isContentEditable || ["INPUT", "TEXTAREA", "SELECT"].includes(node.tagName));
}

function startIndex(count: number): number {
  const n = Number(window.location.hash.slice(1));
  return Number.isInteger(n) && n > 0 ? Math.min(n - 1, Math.max(0, count - 1)) : 0;
}

export default function PresentLesson() {
  return (
    <RequireRole role="teacher">
      <Loader />
    </RequireRole>
  );
}

function Loader() {
  const { lessonId = "" } = useParams();
  const [params, setParams] = useSearchParams();
  const notesView = params.get("view") === "notes";
  const [chosen, choose] = useSlideSet("lesson", "teacher", true);
  // The notes window follows the stage's set, which it names in the address.
  const asked = params.get("set");
  const set: SlideSet = notesView && (asked === "student" || asked === "teacher") ? asked : chosen;
  const lesson = useLoad(() => teachApi.lesson(lessonId), [lessonId]);
  const deck = useLoad(() => api.lessonSlides(lessonId, set), [lessonId, set]);
  const slug = lesson.data?.chapter_slug;
  const chapter = useLoad(() => (slug ? loadTeachChapter(slug) : Promise.resolve(null)), [slug]);

  const error = lesson.error ?? deck.error ?? chapter.error;
  if (error && !(lesson.data && deck.data && chapter.data)) {
    return (
      <div className="flex h-full flex-col bg-canvas">
        <Failure
          error={error}
          onRetry={() => {
            lesson.reload();
            deck.reload();
            chapter.reload();
          }}
        />
      </div>
    );
  }
  // The notes window waits for the set the stage named. The stage keeps the
  // deck it has while another set loads, so its timer and place survive the
  // switch.
  if (!lesson.data || !deck.data || !chapter.data || (notesView && deck.data.set !== set)) {
    return (
      <div className="flex h-full flex-col bg-canvas">
        <Loading label="Getting the lesson ready…" />
      </div>
    );
  }
  if (notesView) {
    return (
      <NotesWindow
        lesson={lesson.data}
        deck={deck.data}
        chapter={chapter.data}
        onSet={(next) => setParams({ view: "notes", set: next }, { replace: true })}
      />
    );
  }
  return (
    <Stage
      lesson={lesson.data}
      deck={deck.data}
      chapter={chapter.data}
      switcher={<SlideSetSwitch value={set} onChange={choose} />}
    />
  );
}

/* ------------------------------------------------------------------------
   The stage.
   ------------------------------------------------------------------------ */

function Stage({ lesson, deck, chapter, switcher }: { lesson: TeachLesson; deck: Deck; chapter: Chapter; switcher: ReactNode }) {
  const navigate = useNavigate();
  const items = useMemo(() => presentItems(lesson, deck, chapter), [lesson, deck, chapter]);
  const last = items.length - 1;
  const [index, setIndex] = useState(() => startIndex(items.length));
  // When the items change, such as on a switch to the other set of slides,
  // stay on the same item, or the nearest one before it that both orders
  // share: a section, a problem, or one of the teacher's own slides.
  const [shownItems, setShownItems] = useState(items);
  if (shownItems !== items) {
    setShownItems(items);
    setIndex(followItem(shownItems, items, index));
  }
  const [notes, setNotes] = useState(false);
  const [grid, setGrid] = useState(false);
  const [help, setHelp] = useState(false);
  const [black, setBlack] = useState(false);
  const [playing, setPlaying] = useState(false);
  const [full, setFull] = useState(false);
  const [revealed, setRevealed] = useState<Record<string, Part[]>>({});
  const [timer, setTimer] = useState<TimerState>({ running: false, elapsed: 0, since: null });
  const root = useRef<HTMLDivElement>(null);
  const frame = useRef<HTMLDivElement>(null);
  const channel = useRef<BroadcastChannel | null>(null);

  const item = items[index];
  const go = useCallback((to: number) => setIndex(Math.max(0, Math.min(last, to))), [last]);

  useEffect(() => {
    window.history.replaceState(window.history.state, "", `${window.location.pathname}${window.location.search}#${index + 1}`);
    frame.current?.scrollTo({ top: 0 });
    setPlaying(false);
  }, [index]);

  // An edited hash, or another link to this lesson in the same tab, moves to
  // that slide. Writing the hash above doesn't fire this event.
  useEffect(() => {
    const follow = () => setIndex(startIndex(items.length));
    window.addEventListener("hashchange", follow);
    return () => window.removeEventListener("hashchange", follow);
  }, [items.length]);

  const toggleTimer = useCallback(() => {
    setTimer((t) =>
      t.running ? { running: false, elapsed: timerMs(t, Date.now()), since: null } : { running: true, elapsed: t.elapsed, since: Date.now() },
    );
  }, []);
  const resetTimer = useCallback(() => setTimer({ running: false, elapsed: 0, since: null }), []);

  const partsOf = (entry: PresentItem | undefined): Part[] =>
    entry?.kind === "problem"
      ? ([entry.problem.hint ? "hint" : null, entry.problem.answer ? "answer" : null, entry.problem.solution ? "solution" : null].filter(
          Boolean,
        ) as Part[])
      : [];
  const shownParts = item ? (revealed[item.key] ?? []) : [];

  const reveal = useCallback(
    (part?: Part) => {
      if (!item || item.kind !== "problem") return;
      const available = partsOf(item);
      setRevealed((current) => {
        const now = current[item.key] ?? [];
        if (part) {
          if (!available.includes(part)) return current;
          return { ...current, [item.key]: now.includes(part) ? now.filter((p) => p !== part) : [...now, part] };
        }
        const next = available.find((p) => !now.includes(p));
        return next ? { ...current, [item.key]: [...now, next] } : current;
      });
    },
    // partsOf reads only the item.
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [item],
  );

  // The notes window follows the stage, and can move it.
  const stepRef = useRef({ go, index, toggleTimer, resetTimer });
  stepRef.current = { go, index, toggleTimer, resetTimer };
  useEffect(() => {
    if (typeof BroadcastChannel === "undefined") return;
    const bc = new BroadcastChannel(channelName(lesson.id));
    channel.current = bc;
    bc.onmessage = (event: MessageEvent<PresentMessage>) => {
      const message = event.data;
      const { go: move, index: at, toggleTimer: toggle, resetTimer: reset } = stepRef.current;
      if (message.type === "go") move(message.index);
      else if (message.type === "step") move(at + message.by);
      else if (message.type === "timer") (message.action === "toggle" ? toggle : reset)();
      else if (message.type === "hello") setTimer((t) => ({ ...t }));
    };
    return () => {
      bc.close();
      channel.current = null;
    };
  }, [lesson.id]);
  useEffect(() => {
    channel.current?.postMessage({ type: "state", index, timer, reveal: shownParts.length, set: deck.set } satisfies PresentMessage);
  }, [index, timer, shownParts.length, deck.set]);

  useEffect(() => {
    const onChange = () => setFull(!!document.fullscreenElement);
    document.addEventListener("fullscreenchange", onChange);
    return () => document.removeEventListener("fullscreenchange", onChange);
  }, []);
  const toggleFull = useCallback(() => {
    if (document.fullscreenElement) void document.exitFullscreen().catch(() => undefined);
    else void root.current?.requestFullscreen?.().catch(() => undefined);
  }, []);

  const exit = useCallback(() => {
    if (document.fullscreenElement) void document.exitFullscreen().catch(() => undefined);
    const idx = (window.history.state as { idx?: number } | null)?.idx ?? 0;
    if (idx > 0) navigate(-1);
    else navigate(`/teach/lessons/${lesson.id}`);
  }, [navigate, lesson.id]);

  const openNotesWindow = useCallback(() => {
    window.open(`/teach/present/${lesson.id}?view=notes&set=${deck.set}#${index + 1}`, `stats-notes-${lesson.id}`, "width=980,height=720");
  }, [lesson.id, index, deck.set]);

  const canPlay = item?.kind === "slide" && !!deck.lecture && item.slide.start !== null && item.slide.end !== null;

  useEffect(() => {
    function onKey(event: KeyboardEvent) {
      if (event.metaKey || event.ctrlKey || event.altKey || typing(event.target)) return;
      const key = event.key;
      if (black) {
        event.preventDefault();
        setBlack(false);
        return;
      }
      if (grid || help) {
        if (key === "Escape" || key === "g" || key === "G" || key === "o" || key === "O" || key === "?") {
          event.preventDefault();
          setGrid(false);
          setHelp(false);
        }
        return;
      }
      switch (key) {
        case "ArrowRight":
        case "PageDown":
        case " ":
          event.preventDefault();
          go(index + (event.shiftKey && key === " " ? -1 : 1));
          break;
        case "ArrowLeft":
        case "PageUp":
        case "Backspace":
          event.preventDefault();
          go(index - 1);
          break;
        case "ArrowDown":
          event.preventDefault();
          frame.current?.scrollBy({ top: 120, behavior: "smooth" });
          break;
        case "ArrowUp":
          event.preventDefault();
          frame.current?.scrollBy({ top: -120, behavior: "smooth" });
          break;
        case "Home":
          event.preventDefault();
          go(0);
          break;
        case "End":
          event.preventDefault();
          go(last);
          break;
        case "Enter":
        case "r":
        case "R":
          event.preventDefault();
          reveal();
          break;
        case "h":
        case "H":
          reveal("hint");
          break;
        case "a":
        case "A":
          reveal("answer");
          break;
        case "s":
        case "S":
          reveal("solution");
          break;
        case "v":
        case "V":
          event.preventDefault();
          if (canPlay) setPlaying((v) => !v);
          break;
        case "n":
        case "N":
          setNotes((v) => !v);
          break;
        case "w":
        case "W":
          openNotesWindow();
          break;
        case "g":
        case "G":
        case "o":
        case "O":
          setGrid(true);
          break;
        case "t":
        case "T":
          toggleTimer();
          break;
        case "b":
        case "B":
        case ".":
          setBlack(true);
          break;
        case "f":
        case "F":
          toggleFull();
          break;
        case "?":
          setHelp(true);
          break;
        case "Escape":
          if (playing) setPlaying(false);
          else if (!document.fullscreenElement) exit();
          break;
      }
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [black, canPlay, exit, go, grid, help, index, last, openNotesWindow, playing, reveal, toggleFull, toggleTimer]);

  const progress = items.length > 1 ? index / last : 1;

  return (
    <div ref={root} className="presenter flex h-full flex-col bg-canvas" data-tier={deck.tier}>
      <header className="flex h-12 shrink-0 items-center gap-1 border-b border-rule bg-chrome px-2 lg:h-11">
        <button type="button" onClick={exit} className="icon-btn" aria-label="Leave Present mode" title="Leave (Esc)">
          <svg width="14" height="14" viewBox="0 0 14 14" aria-hidden>
            <path d="M3.5 3.5l7 7M10.5 3.5l-7 7" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" />
          </svg>
        </button>
        <p className="ml-1 min-w-0 flex-1 truncate text-[13px] font-medium text-ink-2">
          {lesson.title}
          <span className="hidden font-normal text-ink-3 md:inline">
            {" · "}
            {item?.kind === "title" ? (chapter.title !== lesson.title ? chapter.title : KIND_LABEL.title) : (item?.title ?? "")}
          </span>
        </p>
        <span className="hidden md:inline-flex">{switcher}</span>
        <Timer timer={timer} minutes={lesson.duration_minutes} onToggle={toggleTimer} onReset={resetTimer} />
        <HeaderButton onClick={() => setGrid(true)} title="Overview of every item (G)" label="Overview" />
        <HeaderButton onClick={() => setNotes((v) => !v)} pressed={notes} title="Speaker notes (N)" label="Notes" />
        <HeaderButton onClick={openNotesWindow} title="Open the notes in a second window (W)" label="Notes window" wide />
        <HeaderButton onClick={() => setBlack(true)} title="Blackout (B)" label="Blackout" wide />
        <button type="button" onClick={toggleFull} aria-pressed={full} aria-label={full ? "Leave full screen" : "Full screen"} title="Full screen (F)" className="icon-btn">
          <FullIcon full={full} />
        </button>
      </header>
      <div className="h-0.5 shrink-0" aria-hidden>
        <div className="h-full origin-left bg-tier transition-transform duration-150 ease-out" style={{ transform: `scaleX(${progress})` }} />
      </div>

      <div className={`flex min-h-0 flex-1 ${notes ? "flex-col lg:flex-row" : "flex-col"}`}>
        <div className="presenter-well min-h-0 flex-1 p-3 sm:p-6">
          <div
            className="slide-stage select-text"
            role="group"
            aria-roledescription="slide"
            aria-label={`Item ${index + 1} of ${items.length}`}
            onClick={(event) => {
              const target = event.target as HTMLElement;
              if (target.closest("a, button, input, select, textarea, label, summary, video, figure.demo, .codeblock")) return;
              if (window.getSelection()?.toString()) return;
              const box = event.currentTarget.getBoundingClientRect();
              go(event.clientX < box.left + box.width / 4 ? index - 1 : index + 1);
            }}
          >
            {item?.kind === "slide" && playing && canPlay && deck.lecture ? (
              <Segment
                key={`${item.key}-video`}
                src={deck.lecture.video.src}
                captions={deck.lecture.captions}
                poster={item.slide.image}
                start={item.slide.start!}
                end={item.slide.end!}
                onDone={() => setPlaying(false)}
              />
            ) : (
              item && (
                <ItemView
                  key={item.key}
                  item={item}
                  lesson={lesson}
                  chapter={chapter}
                  deck={deck}
                  frame={frame}
                  revealed={shownParts}
                  onReveal={reveal}
                  canPlay={canPlay}
                  onPlay={() => setPlaying(true)}
                />
              )
            )}
          </div>
        </div>
        {notes && (
          <aside
            aria-label="Speaker notes"
            className="max-h-[42%] shrink-0 overflow-y-auto overscroll-contain border-t border-rule bg-chrome px-5 py-4 lg:max-h-none lg:w-[26rem] lg:border-l lg:border-t-0"
          >
            <NotesBody item={item} next={items[index + 1]} teacherNotes={lesson.teacher_notes} />
          </aside>
        )}
      </div>

      <footer className="flex h-12 shrink-0 items-center gap-2 border-t border-rule bg-chrome px-2 lg:h-11">
        <button type="button" onClick={() => go(index - 1)} disabled={index === 0} className="btn btn-ghost">
          <span aria-hidden>←</span> <span className="hidden sm:inline">Previous</span>
        </button>
        <p className="flex-1 text-center text-[12.5px] tabular-nums text-ink-3" aria-live="polite">
          {index + 1} / {items.length}
          {item && <span className="ml-2 hidden text-ink-4 sm:inline">{KIND_LABEL[item.kind]}</span>}
        </p>
        <button type="button" onClick={() => setHelp(true)} className="hidden text-[11.5px] text-ink-4 hover:text-ink lg:inline">
          <span className="kbd">?</span> keys
        </button>
        <button type="button" onClick={() => go(index + 1)} disabled={index >= last} className="btn btn-ghost">
          <span className="hidden sm:inline">Next</span> <span aria-hidden>→</span>
        </button>
      </footer>

      {grid && (
        <Overlay title="Overview" onClose={() => setGrid(false)}>
          <ol className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-5">
            {items.map((entry, i) => (
              <li key={entry.key}>
                <button
                  type="button"
                  onClick={() => {
                    go(i);
                    setGrid(false);
                  }}
                  aria-current={i === index ? "step" : undefined}
                  className={`block w-full overflow-hidden rounded-lg bg-raise text-left transition-shadow ${
                    i === index ? "shadow-[inset_0_0_0_2px_var(--accent)]" : "shadow-[inset_0_0_0_1px_var(--rule-strong)] hover:shadow-[inset_0_0_0_1px_var(--ink-4)]"
                  }`}
                >
                  {entry.kind === "slide" ? (
                    <SlideThumb slide={entry.slide} />
                  ) : (
                    <span className="flex aspect-video items-center justify-center bg-sunk p-3 text-center font-serif text-[13px] leading-snug text-ink-2">
                      <span className="line-clamp-3">
                        <Markdown variant="inline">{entry.title}</Markdown>
                      </span>
                    </span>
                  )}
                  <span className="flex items-baseline gap-1.5 px-2 py-1.5 text-[11.5px]">
                    <span className="tabular-nums text-ink-4">{i + 1}</span>
                    <span className="font-medium text-ink-3">{entry.kind === "problem" ? entry.label : entry.kind === "section" ? entry.number : KIND_LABEL[entry.kind]}</span>
                  </span>
                </button>
              </li>
            ))}
          </ol>
        </Overlay>
      )}

      {help && (
        <Overlay title="Keys" onClose={() => setHelp(false)}>
          <dl className="grid max-w-xl gap-x-6 gap-y-2 text-[14px] sm:grid-cols-[auto_1fr]">
            {KEYS.map(([keys, what]) => (
              <div key={what} className="contents">
                <dt className="flex flex-wrap gap-1">
                  {keys.map((k) => (
                    <span key={k} className="kbd">
                      {k}
                    </span>
                  ))}
                </dt>
                <dd className="text-ink-2">{what}</dd>
              </div>
            ))}
          </dl>
        </Overlay>
      )}

      {black && (
        <button type="button" onClick={() => setBlack(false)} aria-label="End the blackout" className="fixed inset-0 z-50 cursor-default bg-black" />
      )}
    </div>
  );
}

const KEYS: [string[], string][] = [
  [["→", "Space", "Page Down"], "Next item"],
  [["←", "Page Up"], "Previous item"],
  [["↑", "↓"], "Scroll a long section"],
  [["Enter", "R"], "Reveal the next part of a problem"],
  [["H", "A", "S"], "Show or hide the hint, answer, or working"],
  [["V"], "Play this slide's part of the lecture"],
  [["N"], "Speaker notes"],
  [["W"], "Notes in a second window"],
  [["G"], "Overview"],
  [["T"], "Start or pause the timer"],
  [["B", "."], "Blackout; any key ends it"],
  [["F"], "Full screen"],
  [["Esc"], "Stop the video, or leave"],
];

function HeaderButton({ onClick, title, label, pressed, wide = false }: { onClick: () => void; title: string; label: string; pressed?: boolean; wide?: boolean }) {
  return (
    <button
      type="button"
      onClick={onClick}
      title={title}
      aria-pressed={pressed}
      className={`btn btn-ghost min-h-8! px-2! ${wide ? "hidden lg:inline-flex" : "hidden sm:inline-flex"}`}
    >
      {label}
    </button>
  );
}

function Overlay({ title, onClose, children }: { title: string; onClose: () => void; children: ReactNode }) {
  return (
    <div role="dialog" aria-modal="true" aria-label={title} className="fade-in fixed inset-0 z-40 flex flex-col bg-[color-mix(in_oklab,var(--canvas)_96%,transparent)] backdrop-blur-sm">
      <div className="flex h-12 shrink-0 items-center gap-2 border-b border-rule px-4">
        <p className="flex-1 text-[14px] font-semibold text-ink">{title}</p>
        <button type="button" className="btn btn-secondary" onClick={onClose}>
          Close
        </button>
      </div>
      <div className="min-h-0 flex-1 overflow-y-auto overscroll-contain p-4 sm:p-6">{children}</div>
    </div>
  );
}

function Timer({ timer, minutes, onToggle, onReset }: { timer: TimerState; minutes: number | null; onToggle: () => void; onReset: () => void }) {
  const [now, setNow] = useState(Date.now());
  useEffect(() => {
    if (!timer.running) return;
    const tick = window.setInterval(() => setNow(Date.now()), 500);
    return () => window.clearInterval(tick);
  }, [timer.running]);
  const ms = timerMs(timer, now);
  const over = minutes ? ms > minutes * 60000 : false;
  return (
    <span className="mr-1 flex items-center gap-0.5">
      <button
        type="button"
        onClick={onToggle}
        title={timer.running ? "Pause the timer (T)" : "Start the timer (T)"}
        className={`btn btn-ghost min-h-8! px-2! tabular-nums ${over ? "text-bad!" : ""}`}
      >
        <span aria-hidden>{timer.running ? "❚❚" : "▶"}</span>
        {clockText(ms)}
        {minutes ? <span className="hidden font-normal text-ink-4 sm:inline">/ {minutes}:00</span> : null}
      </button>
      {ms > 0 && !timer.running && (
        <button type="button" onClick={onReset} className="btn btn-ghost min-h-8! px-1.5! text-[12px]!" title="Reset the timer">
          Reset
        </button>
      )}
    </span>
  );
}

/* ------------------------------------------------------------------------
   One item on the stage.
   ------------------------------------------------------------------------ */

function ItemView({
  item,
  lesson,
  chapter,
  deck,
  frame,
  revealed,
  onReveal,
  canPlay,
  onPlay,
}: {
  item: PresentItem;
  lesson: TeachLesson;
  chapter: Chapter;
  deck: Deck;
  frame: React.RefObject<HTMLDivElement | null>;
  revealed: Part[];
  onReveal: (part?: Part) => void;
  canPlay: boolean;
  onPlay: () => void;
}) {
  if (item.kind === "slide" && item.slide.kind === "lecture" && item.slide.image) {
    return (
      <div ref={frame} className="fade-in absolute inset-0 bg-black">
        <img src={item.slide.image} alt={item.slide.title} className="h-full w-full object-contain" draggable={false} />
        {canPlay && (
          <button
            type="button"
            onClick={onPlay}
            className="absolute bottom-[3cqw] right-[3cqw] flex items-center gap-2 rounded-full bg-black/65 px-4 py-2 text-[max(12px,1.2cqw)] font-medium text-white backdrop-blur hover:bg-black/80"
          >
            <span aria-hidden>▶</span> Play this part <span className="kbd bg-white/15! text-white! shadow-none!">V</span>
          </button>
        )}
      </div>
    );
  }
  if (item.kind === "slide") {
    return (
      <SlideFrame slide={item.slide} tier={deck.tier} frame={frame}>
        {canPlay && (
          <button
            type="button"
            onClick={onPlay}
            className="absolute bottom-[3cqw] right-[3cqw] flex items-center gap-2 rounded-full bg-[color-mix(in_oklab,var(--ink)_80%,transparent)] px-4 py-2 font-sans text-[max(12px,1.2cqw)] font-medium text-canvas backdrop-blur hover:bg-ink"
          >
            <span aria-hidden>▶</span> Play this part <span className="kbd">V</span>
          </button>
        )}
      </SlideFrame>
    );
  }
  if (item.kind === "title") {
    return (
      <div ref={frame} className="slide-frame fade-in justify-center" data-kind="title">
        <p className="flex items-center gap-2 text-[0.8em] text-ink-3">
          <TierDot tier={deck.tier} />
          {TIER_LABEL[deck.tier]}
          {lesson.class_name ? ` · ${lesson.class_name}` : ""}
          {lesson.scheduled_on ? ` · ${formatDate(lesson.scheduled_on)}` : ""}
        </p>
        <h1 className="slide-title mt-[0.4em] text-[2.4em]!">{lesson.title}</h1>
        {lesson.title !== chapter.title && <p className="mt-[0.3em] font-serif text-[1.05em] text-ink-3">{chapter.title}</p>}
        {chapter.question && <p className="mt-[0.8em] max-w-[36em] font-serif text-[1.05em] italic text-ink-3">{chapter.question}</p>}
        {lesson.objectives.trim() && (
          <div className="slide-body mt-[1.2em] max-w-[40em] text-left text-[0.85em]">
            <p className="font-sans text-[0.8em] font-semibold text-ink-3">What this lesson is for</p>
            <Markdown variant="plain">{lesson.objectives}</Markdown>
          </div>
        )}
      </div>
    );
  }
  if (item.kind === "section") {
    return (
      <div ref={frame} className="slide-frame fade-in">
        <p className="font-sans text-[0.7em] font-semibold uppercase tracking-[0.06em] text-tier">{item.number}</p>
        <h2 className="slide-title mt-[0.2em]">
          <Markdown variant="inline">{item.title}</Markdown>
        </h2>
        <div className="slide-body">
          <Markdown variant={item.deep ? "deep" : "chapter"}>{item.body}</Markdown>
        </div>
      </div>
    );
  }
  const { problem } = item;
  const choice = (problem.type === "mcq" || problem.type === "msq") && problem.choices.length > 0;
  const answerShown = revealed.includes("answer");
  return (
    <div ref={frame} className="slide-frame fade-in">
      <p className="flex flex-wrap items-center gap-2 font-sans text-[0.7em] font-semibold text-tier">
        <span className="uppercase tracking-[0.06em]">{item.label}</span>
        <span className="text-[12px] font-normal">
          <ProblemChips problem={problem} />
        </span>
      </p>
      <h2 className="slide-title mt-[0.2em] text-[1.5em]!">
        <Markdown variant="inline">{problem.title || item.label}</Markdown>
      </h2>
      <div className="slide-body">
        <Markdown variant="plain">{problem.problem}</Markdown>
        {choice && (
          <ol className="mt-[0.6em] grid gap-[0.35em] sm:grid-cols-2">
            {problem.choices.map((text, i) => {
              const letter = LETTERS[i];
              const right = answerShown && problem.correct.includes(letter);
              return (
                <li
                  key={letter}
                  className={`flex items-start gap-[0.5em] rounded-[0.4em] px-[0.6em] py-[0.35em] ${
                    right ? "bg-[color-mix(in_oklab,var(--good)_12%,transparent)] shadow-[inset_0_0_0_2px_var(--good)]" : "shadow-[inset_0_0_0_1px_var(--rule-strong)]"
                  }`}
                >
                  <span className={`font-sans font-semibold ${right ? "text-good" : "text-ink-3"}`}>{letter}</span>
                  <span className="min-w-0 flex-1">
                    <Markdown variant="inline">{text}</Markdown>
                  </span>
                </li>
              );
            })}
          </ol>
        )}
        {problem.type === "nat" && problem.numeric && answerShown && (
          <p className="mt-[0.5em] font-sans text-[0.8em] text-ink-3">
            Checked value {problem.numeric.value}, to within {problem.numeric.tolerance}
          </p>
        )}
        <div className="mt-[0.9em] space-y-[0.6em]">
          {(["hint", "answer", "solution"] as Part[]).map((part) => {
            const text = part === "hint" ? problem.hint : part === "answer" ? problem.answer : problem.solution;
            if (!text) return null;
            const label = part === "hint" ? "Hint" : part === "answer" ? "Answer" : "Working";
            if (!revealed.includes(part)) {
              return (
                <button
                  key={part}
                  type="button"
                  onClick={() => onReveal(part)}
                  className="mr-[0.5em] inline-flex items-center gap-[0.4em] rounded-full px-[0.8em] py-[0.25em] font-sans text-[0.7em] font-medium text-ink-3 shadow-[inset_0_0_0_1px_var(--rule-strong)] hover:text-ink"
                >
                  Show {label.toLowerCase()} <span className="kbd">{part === "hint" ? "H" : part === "answer" ? "A" : "S"}</span>
                </button>
              );
            }
            return (
              <div key={part} className="fade-in rounded-[0.5em] bg-chrome px-[0.9em] py-[0.6em] shadow-[inset_0_0_0_1px_var(--rule)]">
                <p className="font-sans text-[0.65em] font-semibold uppercase tracking-[0.06em] text-ink-3">{label}</p>
                <Markdown variant="plain">{text}</Markdown>
              </div>
            );
          })}
        </div>
        {problem.style && <p className="sr-only">Style: {STYLE_LABEL[problem.style] ?? problem.style}</p>}
      </div>
    </div>
  );
}

/* ------------------------------------------------------------------------
   Notes, in the panel and in their own window.
   ------------------------------------------------------------------------ */

function NotesBody({ item, next, teacherNotes }: { item: PresentItem | undefined; next: PresentItem | undefined; teacherNotes: string }) {
  const notes = itemNotes(item);
  return (
    <div>
      {notes.length === 0 ? (
        <p className="text-[13px] text-ink-4">{item?.kind === "section" ? "Sections have no speaker notes. Your lesson notes are below." : "No notes for this item."}</p>
      ) : (
        notes.map((note) => (
          <div key={note.label} className="mb-4">
            <p className="text-[12px] font-semibold text-ink-3">{note.label}</p>
            <div className="slide-notes mt-1 text-[14.5px] leading-relaxed text-ink-2">
              <Markdown variant="plain">{note.text}</Markdown>
            </div>
          </div>
        ))
      )}
      {teacherNotes.trim() && (
        <div className="mt-4 border-t border-rule pt-3">
          <p className="text-[12px] font-semibold text-ink-3">Your notes for this lesson</p>
          <div className="slide-notes mt-1 text-[14px] leading-relaxed text-ink-2">
            <Markdown variant="plain">{teacherNotes}</Markdown>
          </div>
        </div>
      )}
      {next && (
        <p className="mt-4 border-t border-rule pt-3 text-[12.5px] text-ink-3">
          Next: <span className="text-ink-2"><Markdown variant="inline">{next.title}</Markdown></span>
        </p>
      )}
    </div>
  );
}

function NotesWindow({
  lesson,
  deck,
  chapter,
  onSet,
}: {
  lesson: TeachLesson;
  deck: Deck;
  chapter: Chapter;
  /** Called when the stage has switched to another set of slides. */
  onSet: (set: SlideSet) => void;
}) {
  const items = useMemo(() => presentItems(lesson, deck, chapter), [lesson, deck, chapter]);
  const [index, setIndex] = useState(() => startIndex(items.length));
  const [timer, setTimer] = useState<TimerState>({ running: false, elapsed: 0, since: null });
  const [linked, setLinked] = useState(false);
  const channel = useRef<BroadcastChannel | null>(null);
  const onSetRef = useRef(onSet);
  onSetRef.current = onSet;

  useEffect(() => {
    if (typeof BroadcastChannel === "undefined") return;
    const bc = new BroadcastChannel(channelName(lesson.id));
    channel.current = bc;
    bc.onmessage = (event: MessageEvent<PresentMessage>) => {
      if (event.data.type === "state") {
        if (event.data.set && event.data.set !== deck.set) {
          onSetRef.current(event.data.set);
          return;
        }
        setIndex(event.data.index);
        setTimer(event.data.timer);
        setLinked(true);
      }
    };
    bc.postMessage({ type: "hello" } satisfies PresentMessage);
    return () => bc.close();
  }, [lesson.id, deck.set]);

  const send = useCallback((message: PresentMessage) => channel.current?.postMessage(message), []);

  useEffect(() => {
    function onKey(event: KeyboardEvent) {
      if (event.metaKey || event.ctrlKey || event.altKey || typing(event.target)) return;
      if (["ArrowRight", "PageDown", " "].includes(event.key)) {
        event.preventDefault();
        send({ type: "step", by: 1 });
      } else if (["ArrowLeft", "PageUp", "Backspace"].includes(event.key)) {
        event.preventDefault();
        send({ type: "step", by: -1 });
      } else if (event.key === "t" || event.key === "T") send({ type: "timer", action: "toggle" });
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [send]);

  const item = items[index];
  const next = items[index + 1];
  return (
    <div className="flex h-full flex-col bg-canvas" data-tier={deck.tier}>
      <header className="flex h-12 shrink-0 items-center gap-2 border-b border-rule bg-chrome px-3">
        <p className="min-w-0 flex-1 truncate text-[13px] font-medium text-ink-2">
          Notes · {lesson.title}
        </p>
        <Timer
          timer={timer}
          minutes={lesson.duration_minutes}
          onToggle={() => send({ type: "timer", action: "toggle" })}
          onReset={() => send({ type: "timer", action: "reset" })}
        />
        <span className={`text-[12px] ${linked ? "text-good" : "text-ink-4"}`}>{linked ? "Following the stage" : "Waiting for the stage…"}</span>
      </header>
      <div className="grid min-h-0 flex-1 gap-0 md:grid-cols-[minmax(0,1fr)_minmax(0,1.2fr)]">
        <div className="min-h-0 overflow-y-auto border-b border-rule p-4 md:border-b-0 md:border-r">
          <p className="text-[12px] font-semibold text-ink-3">
            Now · {index + 1} of {items.length}
          </p>
          <ItemCard item={item} />
          {next && (
            <>
              <p className="mt-5 text-[12px] font-semibold text-ink-3">Next</p>
              <ItemCard item={next} small />
            </>
          )}
          <div className="mt-5 flex gap-2">
            <button type="button" className="btn btn-secondary" onClick={() => send({ type: "step", by: -1 })} disabled={index === 0}>
              ← Previous
            </button>
            <button type="button" className="btn btn-primary" onClick={() => send({ type: "step", by: 1 })} disabled={index >= items.length - 1}>
              Next →
            </button>
          </div>
          <ol className="mt-5 space-y-0.5">
            {items.map((entry, i) => (
              <li key={entry.key}>
                <button
                  type="button"
                  onClick={() => send({ type: "go", index: i })}
                  className={`flex w-full items-baseline gap-2 rounded px-2 py-1 text-left text-[12.5px] ${i === index ? "bg-[color-mix(in_oklab,var(--accent)_12%,transparent)] text-ink" : "text-ink-3 hover:bg-chrome"}`}
                >
                  <span className="w-6 shrink-0 tabular-nums text-ink-4">{i + 1}</span>
                  <span className="min-w-0 flex-1 truncate">
                    <Markdown variant="inline">{entry.title}</Markdown>
                  </span>
                </button>
              </li>
            ))}
          </ol>
        </div>
        <div className="min-h-0 overflow-y-auto p-5">
          <NotesBody item={item} next={undefined} teacherNotes={lesson.teacher_notes} />
          <p className="mt-6 text-[12px] text-ink-4">
            Keep this window on your screen and the stage on the projector.{" "}
            <Link to={`/teach/present/${lesson.id}`} className="text-accent underline">
              Open the stage here
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}

function ItemCard({ item, small = false }: { item: PresentItem | undefined; small?: boolean }) {
  if (!item) return null;
  return (
    <div className={`mt-1.5 overflow-hidden rounded-lg bg-raise shadow-[inset_0_0_0_1px_var(--rule-strong)] ${small ? "max-w-72" : ""}`}>
      {item.kind === "slide" ? <SlideThumb slide={item.slide} /> : null}
      <div className="px-3 py-2">
        <p className="text-[11.5px] text-ink-4">{item.kind === "problem" ? item.label : item.kind === "section" ? item.number : KIND_LABEL[item.kind]}</p>
        <p className={`font-serif leading-snug text-ink ${small ? "text-[14px]" : "text-[17px]"}`}>
          <Markdown variant="inline">{item.title}</Markdown>
        </p>
      </div>
    </div>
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
