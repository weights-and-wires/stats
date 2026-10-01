import { useCallback, useEffect, useId, useRef, useState } from "react";

import Markdown from "./Markdown";
import type { Lecture, LectureSection } from "../lib/api";

export const SPEEDS = [0.75, 1, 1.25, 1.5, 1.75, 2];

/** Seconds as `m:ss`, or `h:mm:ss` past an hour. */
export function clock(seconds: number): string {
  const total = Math.max(0, Math.round(seconds));
  const h = Math.floor(total / 3600);
  const m = Math.floor((total % 3600) / 60);
  const s = String(total % 60).padStart(2, "0");
  return h > 0 ? `${h}:${String(m).padStart(2, "0")}:${s}` : `${m}:${s}`;
}

/** A duration in words for a label, such as "7 min". */
export function minutes(seconds: number): string {
  return seconds < 60 ? `${Math.round(seconds)} s` : `${Math.round(seconds / 60)} min`;
}

function clamp(time: number, limit: number): number {
  if (!Number.isFinite(limit) || limit <= 0) return Math.max(0, time);
  return Math.min(Math.max(0, time), limit);
}

/** The section playing at `time`, or null in a gap. */
function sectionAt(sections: LectureSection[], time: number): LectureSection | null {
  return sections.find((section) => time >= section.start && time < section.end) ?? null;
}

/**
 * Keep a lesson's playhead on a visible section. Hidden stretches are skipped
 * on playback; this does the same when a seek lands in one, choosing the
 * nearer visible edge so a backward drag is not thrown forward.
 */
function snapVisible(time: number, visible: LectureSection[], all: LectureSection[], restricted: boolean): number {
  if (!restricted || visible.length === 0) return time;
  const here = sectionAt(all, time);
  if (!here || visible.some((section) => section.id === here.id)) {
    const first = visible[0];
    if (first && time < first.start) return first.start;
    const last = visible[visible.length - 1];
    if (last && time > last.end) return last.end;
    return time;
  }
  const next = visible.find((section) => section.start >= here.end - 0.05);
  const prev = [...visible].reverse().find((section) => section.end <= here.start + 0.05);
  const prevAt = prev ? Math.max(prev.start, prev.end - 0.05) : null;
  const nextAt = next ? next.start : null;
  if (prevAt === null) return nextAt ?? time;
  if (nextAt === null) return prevAt;
  return time - prevAt <= nextAt - time ? prevAt : nextAt;
}

function bufferedEnd(node: HTMLVideoElement): number {
  let end = 0;
  for (let i = 0; i < node.buffered.length; i++) end = Math.max(end, node.buffered.end(i));
  return end;
}

/**
 * A lecture video with its captions, a clickable list of its sections, and
 * its own playback controls.
 *
 * Pass `only` to play some of the sections: the list shows those alone, and
 * playback skips over the rest, which is how a lesson's hidden slides stay
 * out of the student's video. `onSection` is called with each section the
 * viewer reaches.
 *
 * The captions come from another origin, so the video asks for them with
 * CORS. The bucket allows it, and without it the browser drops the track.
 * The poster is a plain image behind the video rather than its `poster`,
 * which would load with CORS too. The bucket sends no `Vary: Origin`, so a
 * CORS request can get the copy the browser cached for a plain `<img>` of the
 * same poster elsewhere, such as on /lectures, and fail. Every picture loads
 * without CORS and only the video and its captions load with it.
 *
 * Keys apply while focus is inside the player, so they don't take Space from
 * the rest of the page. Space plays and pauses, the arrows move 5 seconds
 * (15 with Shift), up and down change the volume, M mutes, C toggles captions,
 * and F enters full screen.
 */
export default function LecturePlayer({
  lecture,
  only,
  onSection,
  autoPlay = false,
}: {
  lecture: Lecture;
  only?: string[] | null;
  onSection?: (section: LectureSection) => void;
  autoPlay?: boolean;
}) {
  const helpId = useId();
  const root = useRef<HTMLDivElement>(null);
  const video = useRef<HTMLVideoElement>(null);
  const list = useRef<HTMLOListElement>(null);
  const items = useRef(new Map<string, HTMLButtonElement>());
  const holding = useRef(false);
  const scrubbing = useRef(false);
  const resume = useRef(false);
  const remembered = useRef(1);
  const reported = useRef<string | null>(null);

  const [current, setCurrent] = useState<string | null>(null);
  const [speed, setSpeed] = useState(1);
  const [failed, setFailed] = useState(false);
  const [playing, setPlaying] = useState(false);
  const [waiting, setWaiting] = useState(false);
  const [time, setTime] = useState(0);
  const [duration, setDuration] = useState(lecture.video.duration);
  const [buffered, setBuffered] = useState(0);
  const [muted, setMuted] = useState(false);
  const [volume, setVolume] = useState(1);
  const [captionsOn, setCaptionsOn] = useState(!!lecture.captions);
  const [full, setFull] = useState(false);

  const sections = only ? lecture.sections.filter((section) => only.includes(section.id)) : lecture.sections;
  const hidden = only ? lecture.sections.filter((section) => !only.includes(section.id)) : [];
  const restricted = !!only;
  const active = sections.find((section) => section.id === current) ?? null;
  const shownDuration = sections.reduce((sum, section) => sum + Math.max(0, section.end - section.start), 0);
  const ratio = lecture.video.width && lecture.video.height ? `${lecture.video.width} / ${lecture.video.height}` : "16 / 9";
  const canFull = typeof document !== "undefined" && document.fullscreenEnabled;

  function mediaLimit(): number {
    const node = video.current;
    return node && Number.isFinite(node.duration) ? node.duration : duration;
  }

  function place(raw: number): number {
    return snapVisible(clamp(raw, mediaLimit()), sections, lecture.sections, restricted);
  }

  useEffect(() => {
    if (video.current) video.current.playbackRate = speed;
  }, [speed]);

  useEffect(() => {
    const node = video.current;
    if (!node) return;
    const apply = () => {
      const mode = captionsOn ? "showing" : "hidden";
      for (let i = 0; i < node.textTracks.length; i++) node.textTracks[i].mode = mode;
    };
    apply();
    node.textTracks.addEventListener("addtrack", apply);
    return () => node.textTracks.removeEventListener("addtrack", apply);
  }, [captionsOn, lecture.video.src]);

  useEffect(() => {
    const onChange = () => setFull(document.fullscreenElement === root.current);
    document.addEventListener("fullscreenchange", onChange);
    return () => document.removeEventListener("fullscreenchange", onChange);
  }, []);

  useEffect(() => {
    setTime(0);
    setCurrent(null);
    setFailed(false);
    setPlaying(false);
    setDuration(lecture.video.duration);
    reported.current = null;
  }, [lecture.video.src]);

  useEffect(() => {
    if (!current) return;
    const item = items.current.get(current);
    const box = list.current;
    if (!item || !box) return;
    const itemRect = item.getBoundingClientRect();
    const boxRect = box.getBoundingClientRect();
    if (itemRect.top < boxRect.top) box.scrollTop -= boxRect.top - itemRect.top;
    else if (itemRect.bottom > boxRect.bottom) box.scrollTop += itemRect.bottom - boxRect.bottom;
  }, [current]);

  function toggle() {
    const node = video.current;
    if (!node) return;
    if (node.paused) void node.play().catch(() => undefined);
    else node.pause();
  }

  function commit(raw: number, andPlay: boolean) {
    const node = video.current;
    const next = place(raw);
    holding.current = false;
    scrubbing.current = false;
    if (node) node.currentTime = next;
    setTime(next);
    if (andPlay) void node?.play().catch(() => setPlaying(false));
  }

  function nudge(delta: number) {
    commit((video.current?.currentTime ?? time) + delta, false);
  }

  function beginScrub() {
    const node = video.current;
    resume.current = !!node && !node.paused;
    scrubbing.current = true;
    holding.current = true;
    node?.pause();
  }

  function scrub(raw: number) {
    holding.current = true;
    const next = clamp(raw, mediaLimit());
    if (video.current) video.current.currentTime = next;
    setTime(next);
  }

  const seek = useCallback((section: LectureSection) => {
    const node = video.current;
    if (!node) return;
    holding.current = false;
    node.currentTime = section.start;
    setTime(section.start);
    void node.play().catch(() => undefined);
  }, []);

  function onTime() {
    const node = video.current;
    if (!node) return;
    if (holding.current) return;
    const t = node.currentTime;
    setTime(t);
    setBuffered(bufferedEnd(node));
    const here = sectionAt(lecture.sections, t);
    if (only && here && !only.includes(here.id)) {
      const next = sections.find((section) => section.start >= here.end - 0.01);
      if (next) node.currentTime = next.start;
      else {
        node.pause();
        const last = sections[sections.length - 1];
        if (last) node.currentTime = last.end;
      }
      return;
    }
    const id = here && sections.some((section) => section.id === here.id) ? here.id : null;
    if (id !== current) setCurrent(id);
    if (here && id && reported.current !== here.id) {
      reported.current = here.id;
      onSection?.(here);
    }
  }

  function setVolumeTo(value: number) {
    const node = video.current;
    if (!node) return;
    const next = Math.min(1, Math.max(0, value));
    node.volume = next;
    node.muted = next === 0;
    if (next > 0) remembered.current = next;
    setVolume(next);
    setMuted(next === 0);
  }

  function toggleMute() {
    if (muted || volume === 0) setVolumeTo(remembered.current || 1);
    else {
      remembered.current = volume || 1;
      const node = video.current;
      if (node) node.muted = true;
      setMuted(true);
    }
  }

  function toggleFull() {
    const node = root.current;
    if (!node || !canFull) return;
    if (document.fullscreenElement) void document.exitFullscreen().catch(() => undefined);
    else void node.requestFullscreen().catch(() => undefined);
  }

  function onKeyDown(event: React.KeyboardEvent<HTMLDivElement>) {
    const target = event.target as HTMLElement;
    if (target.closest("input, textarea, select, a")) return;
    const key = event.key;
    const onButton = !!target.closest("button");
    if (key === " " || key === "k" || key === "K") {
      if (onButton && key === " ") return;
      event.preventDefault();
      toggle();
    } else if (key === "ArrowLeft" || key === "ArrowRight") {
      event.preventDefault();
      nudge((key === "ArrowLeft" ? -1 : 1) * (event.shiftKey ? 15 : 5));
    } else if (key === "ArrowUp" || key === "ArrowDown") {
      event.preventDefault();
      setVolumeTo(volume + (key === "ArrowUp" ? 0.05 : -0.05));
    } else if (key === "Home") {
      event.preventDefault();
      commit(0, false);
    } else if (key === "End") {
      event.preventDefault();
      commit(mediaLimit(), false);
    } else if (key === "m" || key === "M") {
      event.preventDefault();
      toggleMute();
    } else if (key === "f" || key === "F") {
      event.preventDefault();
      toggleFull();
    } else if ((key === "c" || key === "C") && lecture.captions) {
      event.preventDefault();
      setCaptionsOn((on) => !on);
    }
  }

  const quiet = muted || volume === 0;

  return (
    <div
      ref={root}
      tabIndex={-1}
      onKeyDown={onKeyDown}
      className={`bg-raise shadow-[inset_0_0_0_1px_var(--rule-strong)] outline-none ${
        full ? "flex h-full flex-col rounded-none" : "rounded-xl"
      }`}
    >
      <p id={helpId} className="sr-only">
        Space plays and pauses. Arrow keys move 5 seconds, or 15 seconds with Shift. Up and down change the volume. M
        mutes. C turns captions on or off. F enters full screen.
      </p>
      <div
        className={`relative bg-black ${full ? "min-h-0 flex-1" : "overflow-hidden rounded-t-xl"}`}
        style={full ? undefined : { aspectRatio: ratio }}
      >
        {failed ? (
          <div className="absolute inset-0 flex items-center justify-center p-6 text-center text-[14px] text-white/80">
            The video didn't load. Check your connection, then reload the page.
          </div>
        ) : (
          <>
            {lecture.video.poster && (
              <img src={lecture.video.poster} alt="" className="absolute inset-0 h-full w-full object-contain" draggable={false} />
            )}
            <video
              ref={video}
              className="lecture-video absolute inset-0 h-full w-full cursor-pointer object-contain"
              playsInline
              preload="metadata"
              autoPlay={autoPlay}
              tabIndex={-1}
              crossOrigin="anonymous"
              aria-label={lecture.title}
              onClick={() => {
                toggle();
                root.current?.focus({ preventScroll: true });
              }}
              onTimeUpdate={onTime}
              onPlay={() => {
                setPlaying(true);
                setWaiting(false);
              }}
              onPause={() => {
                if (!scrubbing.current) setPlaying(false);
              }}
              onWaiting={() => setWaiting(true)}
              onCanPlay={() => setWaiting(false)}
              onEnded={() => setPlaying(false)}
              onVolumeChange={() => {
                const node = video.current;
                if (!node) return;
                setMuted(node.muted);
                setVolume(node.volume);
              }}
              onLoadedMetadata={() => {
                const node = video.current;
                if (!node) return;
                node.playbackRate = speed;
                if (Number.isFinite(node.duration)) setDuration(node.duration);
                const first = sections[0];
                if (only && first && node.currentTime < first.start) node.currentTime = first.start;
              }}
              onError={() => setFailed(true)}
            >
              <source src={lecture.video.src} type="video/mp4" onError={() => setFailed(true)} />
              {lecture.captions && <track kind="captions" src={lecture.captions} srcLang="en" label="English" default />}
            </video>
            {!playing && !waiting && (
              <span className="pointer-events-none absolute inset-0 flex items-center justify-center">
                <span className="flex size-16 items-center justify-center rounded-full bg-white/90 text-black shadow-[0_8px_24px_rgb(0_0_0/0.28)]">
                  <PlayGlyph size={22} className="translate-x-px" />
                </span>
              </span>
            )}
            {playing && waiting && (
              <span className="pointer-events-none absolute inset-0 flex items-center justify-center">
                <span className="size-10 animate-spin rounded-full border-2 border-white/30 border-t-white" />
              </span>
            )}
          </>
        )}
      </div>

      {!failed && (
        <div className="relative z-10 shrink-0 border-b border-rule px-2 py-1.5 sm:px-3">
          <div className="flex flex-col-reverse gap-0.5">
            <div className="flex items-center gap-0.5">
              <button
                type="button"
                onClick={toggle}
                aria-label={playing ? "Pause" : "Play"}
                aria-describedby={helpId}
                title={playing ? "Pause (space)" : "Play (space)"}
                className="icon-btn"
              >
                {playing ? <PauseGlyph /> : <PlayGlyph />}
              </button>
              <span className="shrink-0 px-1 text-[12px] tabular-nums text-ink-2">
                {clock(time)}
                <span className="hidden text-ink-4 sm:inline"> / {clock(duration)}</span>
              </span>
              <span className="min-w-0 flex-1" />
              <SpeedMenu speed={speed} onChange={setSpeed} />
              {lecture.captions && (
                <button
                  type="button"
                  onClick={() => setCaptionsOn((on) => !on)}
                  aria-pressed={captionsOn}
                  aria-label={captionsOn ? "Hide captions" : "Show captions"}
                  title={captionsOn ? "Hide captions (C)" : "Show captions (C)"}
                  className={`icon-btn ${captionsOn ? pressed : ""}`}
                >
                  <CaptionsGlyph />
                </button>
              )}
              <div className="flex items-center">
                <button
                  type="button"
                  onClick={toggleMute}
                  aria-pressed={quiet}
                  aria-label={quiet ? "Unmute" : "Mute"}
                  title={quiet ? "Unmute (M)" : "Mute (M)"}
                  className="icon-btn"
                >
                  <VolumeGlyph muted={quiet} />
                </button>
                <input
                  type="range"
                  min={0}
                  max={1}
                  step={0.05}
                  value={quiet ? 0 : volume}
                  aria-label="Volume"
                  className="mr-1 hidden h-4 w-16 cursor-pointer accent-ink sm:block"
                  onChange={(event) => setVolumeTo(Number(event.target.value))}
                />
              </div>
              {canFull && (
                <button
                  type="button"
                  onClick={toggleFull}
                  aria-pressed={full}
                  aria-label={full ? "Exit full screen" : "Full screen"}
                  title={full ? "Exit full screen (F)" : "Full screen (F)"}
                  className={`icon-btn ${full ? pressed : ""}`}
                >
                  <FullGlyph full={full} />
                </button>
              )}
            </div>
            <Timeline
              duration={duration}
              time={time}
              buffered={buffered}
              sections={sections}
              hidden={hidden}
              all={lecture.sections}
              currentId={current}
              onScrubStart={beginScrub}
              onScrub={scrub}
              onScrubEnd={(raw) => commit(raw, resume.current)}
              onKeySeek={(raw) => commit(raw, false)}
            />
          </div>
        </div>
      )}

      <div className="flex shrink-0 items-baseline gap-3 border-b border-rule px-3 py-1.5 text-[12.5px]">
        <span className="min-w-0 flex-1 truncate text-ink">
          {active ? <Markdown variant="inline">{active.title}</Markdown> : <span className="text-ink-3">Sections</span>}
        </span>
        <span className="shrink-0 tabular-nums text-ink-4">
          {restricted
            ? `${sections.length} of ${lecture.sections.length} sections · ${clock(shownDuration)}`
            : `${sections.length} ${sections.length === 1 ? "section" : "sections"} · ${clock(duration)}`}
        </span>
      </div>

      <ol
        ref={list}
        aria-label="Sections of the lecture"
        className={`overflow-y-auto overscroll-contain py-1 ${full ? "max-h-[34%] shrink-0" : "max-h-72"}`}
      >
        {sections.map((section, index) => {
          const on = section.id === current;
          const span = Math.max(0, section.end - section.start);
          const seen = on && span > 0 ? Math.min(1, Math.max(0, (time - section.start) / span)) : 0;
          return (
            <li key={section.id}>
              <button
                type="button"
                ref={(node) => {
                  if (node) items.current.set(section.id, node);
                  else items.current.delete(section.id);
                }}
                onClick={() => seek(section)}
                disabled={failed}
                aria-current={on ? "true" : undefined}
                className={`relative flex w-full items-baseline gap-3 px-3 py-1.5 text-left text-[13.5px] transition-colors disabled:opacity-50 ${
                  on
                    ? "bg-[color-mix(in_oklab,var(--tier)_12%,transparent)] text-ink"
                    : "text-ink-2 hover:bg-[color-mix(in_oklab,var(--ink)_5%,transparent)]"
                }`}
              >
                <span className="w-5 shrink-0 text-right text-[12px] tabular-nums text-ink-4">{index + 1}</span>
                <span className="min-w-0 flex-1">
                  <Markdown variant="inline">{section.title}</Markdown>
                </span>
                <span className="shrink-0 text-[12px] tabular-nums text-ink-4">{clock(section.start)}</span>
                {on && (
                  <span className="absolute inset-x-3 bottom-0 h-px bg-rule" aria-hidden>
                    <span className="block h-full bg-tier" style={{ width: `${seen * 100}%` }} />
                  </span>
                )}
              </button>
            </li>
          );
        })}
      </ol>
    </div>
  );
}

const pressed = "bg-[color-mix(in_oklab,var(--ink)_7%,transparent)] text-ink";

function Timeline({
  duration,
  time,
  buffered,
  sections,
  hidden,
  all,
  currentId,
  onScrubStart,
  onScrub,
  onScrubEnd,
  onKeySeek,
}: {
  duration: number;
  time: number;
  buffered: number;
  sections: LectureSection[];
  hidden: LectureSection[];
  all: LectureSection[];
  currentId: string | null;
  onScrubStart: () => void;
  onScrub: (time: number) => void;
  onScrubEnd: (time: number) => void;
  onKeySeek: (time: number) => void;
}) {
  const bar = useRef<HTMLDivElement>(null);
  const tipRef = useRef<HTMLDivElement>(null);
  const dragging = useRef(false);
  const [hover, setHover] = useState<{ time: number; left: number } | null>(null);

  const played = duration > 0 ? Math.min(1, time / duration) : 0;
  const loaded = duration > 0 ? Math.min(1, buffered / duration) : 0;
  const at = hover ? sectionAt(all, hover.time) : null;
  const skipped = !!at && !sections.some((section) => section.id === at.id);
  const spoken = sectionAt(all, time);
  const spokenTitle = spoken && sections.some((section) => section.id === spoken.id) ? `, ${spoken.title}` : "";

  function timeAt(clientX: number): number | null {
    const rect = bar.current?.getBoundingClientRect();
    if (!rect || rect.width === 0 || duration <= 0) return null;
    const ratio = Math.min(1, Math.max(0, (clientX - rect.left) / rect.width));
    const tipWidth = tipRef.current?.offsetWidth ?? 160;
    const left = Math.min(Math.max(ratio * rect.width, tipWidth / 2), Math.max(tipWidth / 2, rect.width - tipWidth / 2));
    const next = ratio * duration;
    setHover({ time: next, left });
    return next;
  }

  return (
    <div
      ref={bar}
      role="slider"
      tabIndex={0}
      aria-label="Seek"
      aria-valuemin={0}
      aria-valuemax={Math.round(duration)}
      aria-valuenow={Math.round(time)}
      aria-valuetext={`${clock(time)} of ${clock(duration)}${spokenTitle}`}
      className="relative flex h-6 touch-none items-center"
      onPointerDown={(event) => {
        if (duration <= 0) return;
        event.currentTarget.setPointerCapture(event.pointerId);
        dragging.current = true;
        onScrubStart();
        const next = timeAt(event.clientX);
        if (next !== null) onScrub(next);
      }}
      onPointerMove={(event) => {
        const next = timeAt(event.clientX);
        if (dragging.current && next !== null) onScrub(next);
      }}
      onPointerUp={(event) => {
        const wasDragging = dragging.current;
        dragging.current = false;
        if (wasDragging) {
          const next = timeAt(event.clientX);
          if (next !== null) onScrubEnd(next);
        }
        const rect = bar.current?.getBoundingClientRect();
        const inside =
          !!rect &&
          event.clientX >= rect.left &&
          event.clientX <= rect.right &&
          event.clientY >= rect.top &&
          event.clientY <= rect.bottom;
        if (!inside || event.pointerType === "touch") setHover(null);
      }}
      onPointerCancel={() => {
        if (!dragging.current) return;
        dragging.current = false;
        onScrubEnd(time);
      }}
      onPointerLeave={() => {
        if (!dragging.current) setHover(null);
      }}
      onKeyDown={(event) => {
        const step = event.shiftKey ? 15 : 5;
        if (event.key === "ArrowLeft" || event.key === "ArrowRight") {
          event.preventDefault();
          event.stopPropagation();
          onKeySeek(time + (event.key === "ArrowLeft" ? -step : step));
        } else if (event.key === "Home" || event.key === "End") {
          event.preventDefault();
          event.stopPropagation();
          onKeySeek(event.key === "Home" ? 0 : duration);
        }
      }}
    >
      <div className="relative h-1.5 w-full rounded-full bg-rule-strong">
        <span className="absolute inset-y-0 left-0 rounded-full bg-ink/15" style={{ width: `${loaded * 100}%` }} />
        <span className="absolute inset-y-0 left-0 rounded-full bg-ink" style={{ width: `${played * 100}%` }} />
        {duration > 0 &&
          hidden.map((section) => (
            <span
              key={section.id}
              className="absolute inset-y-0"
              style={{
                left: `${(section.start / duration) * 100}%`,
                width: `${((section.end - section.start) / duration) * 100}%`,
                background:
                  "repeating-linear-gradient(-45deg, transparent, transparent 2px, var(--raise) 2px, var(--raise) 3.5px)",
              }}
            />
          ))}
        {duration > 0 &&
          sections.map((section) =>
            section.start < 0.05 ? null : (
              <span
                key={section.id}
                className={`absolute top-1/2 w-px -translate-y-1/2 ${section.id === currentId ? "h-3 bg-tier" : "h-2 bg-ink-4"}`}
                style={{ left: `${(section.start / duration) * 100}%` }}
              />
            ),
          )}
        <span
          className={`absolute top-1/2 size-3 -translate-x-1/2 -translate-y-1/2 rounded-full bg-ink shadow-[0_0_0_2px_var(--raise)] ${
            hover || dragging.current ? "scale-110" : ""
          }`}
          style={{ left: `${played * 100}%` }}
        />
      </div>
      {hover && duration > 0 && (
        <div
          ref={tipRef}
          className="pointer-events-none absolute bottom-full z-10 mb-2 max-w-64 -translate-x-1/2 rounded-md bg-ink px-2 py-1 text-center text-[12px] leading-snug text-on-primary shadow-md"
          style={{ left: hover.left }}
        >
          <span className="tabular-nums">{clock(hover.time)}</span>
          {at &&
            (skipped ? (
              <span className="mt-0.5 block text-[11px] opacity-80">Skipped in this lesson</span>
            ) : (
              <span className="mt-0.5 block">
                <Markdown variant="inline">{at.title}</Markdown>
              </span>
            ))}
        </div>
      )}
    </div>
  );
}

function SpeedMenu({ speed, onChange }: { speed: number; onChange: (speed: number) => void }) {
  const [open, setOpen] = useState(false);
  const menu = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!open) return;
    function onDoc(event: MouseEvent) {
      if (!menu.current?.contains(event.target as Node)) setOpen(false);
    }
    function onKey(event: KeyboardEvent) {
      if (event.key === "Escape") setOpen(false);
    }
    document.addEventListener("mousedown", onDoc);
    document.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("mousedown", onDoc);
      document.removeEventListener("keydown", onKey);
    };
  }, [open]);

  return (
    <div
      ref={menu}
      className={`relative ${open ? "z-30" : ""}`}
      data-speed-menu=""
      onKeyDown={(event) => {
        if (!open) return;
        if (event.key !== "ArrowUp" && event.key !== "ArrowDown" && event.key !== "Escape") return;
        event.preventDefault();
        event.stopPropagation();
        if (event.key === "Escape") {
          setOpen(false);
          return;
        }
        const index = SPEEDS.indexOf(speed);
        const next = SPEEDS[(index + (event.key === "ArrowDown" ? 1 : -1) + SPEEDS.length) % SPEEDS.length];
        if (next !== undefined) onChange(next);
      }}
    >
      <button
        type="button"
        aria-expanded={open}
        aria-haspopup="listbox"
        aria-label={`Playback speed, ${speed} times`}
        title="Playback speed"
        onClick={() => setOpen((value) => !value)}
        className={`icon-btn w-auto! px-1.5 text-[12px] font-medium tabular-nums ${open ? pressed : ""}`}
      >
        {speed}×
      </button>
      {open && (
        <ul
          role="listbox"
          aria-label="Playback speed"
          className="absolute right-0 bottom-full z-20 mb-1 min-w-20 overflow-hidden rounded-lg bg-raise py-1 shadow-[var(--shadow),inset_0_0_0_1px_var(--rule-strong)]"
        >
          {SPEEDS.map((value) => (
            <li key={value} role="presentation">
              <button
                type="button"
                role="option"
                aria-selected={value === speed}
                onClick={() => {
                  onChange(value);
                  setOpen(false);
                }}
                className={`flex w-full items-center px-3 py-1.5 text-left text-[12.5px] tabular-nums ${
                  value === speed
                    ? "bg-[color-mix(in_oklab,var(--ink)_8%,transparent)] text-ink"
                    : "text-ink-3 hover:bg-[color-mix(in_oklab,var(--ink)_5%,transparent)] hover:text-ink"
                }`}
              >
                {value}×
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

function PlayGlyph({ size = 16, className }: { size?: number; className?: string }) {
  return (
    <svg width={size} height={size} viewBox="0 0 14 14" aria-hidden className={className}>
      <path d="M4 2.5v9l7.5-4.5z" fill="currentColor" />
    </svg>
  );
}

function PauseGlyph() {
  return (
    <svg width="16" height="16" viewBox="0 0 16 16" aria-hidden>
      <path d="M4.25 3h2.4v10h-2.4zM9.35 3h2.4v10h-2.4z" fill="currentColor" />
    </svg>
  );
}

function VolumeGlyph({ muted }: { muted: boolean }) {
  return (
    <svg width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden>
      <path d="M2.75 6.25h2.15L8.25 3.4v9.2L4.9 9.75H2.75v-3.5z" fill="currentColor" />
      {muted ? (
        <path d="M11 6.4 14 9.4M14 6.4 11 9.4" stroke="currentColor" strokeWidth="1.3" strokeLinecap="round" />
      ) : (
        <path d="M10.75 6.15a3.1 3.1 0 0 1 0 3.7M12.15 4.55a5.3 5.3 0 0 1 0 6.9" stroke="currentColor" strokeWidth="1.3" strokeLinecap="round" />
      )}
    </svg>
  );
}

function CaptionsGlyph() {
  return (
    <svg width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden>
      <rect x="1.75" y="3.25" width="12.5" height="9.5" rx="1.5" stroke="currentColor" strokeWidth="1.3" />
      <path d="M4.2 7.2h2.3M4.2 9.3h3.3M8.7 7.2h3.1M9.5 9.3h2.3" stroke="currentColor" strokeWidth="1.3" strokeLinecap="round" />
    </svg>
  );
}

function FullGlyph({ full }: { full: boolean }) {
  return (
    <svg width="16" height="16" viewBox="0 0 14 14" fill="none" aria-hidden>
      {full ? (
        <path d="M5 1.5v3.5H1.5M9 1.5v3.5h3.5M12.5 9H9v3.5M1.5 9H5v3.5" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round" />
      ) : (
        <path d="M1.5 4.5v-3h3M9.5 1.5h3v3M12.5 9.5v3h-3M4.5 12.5h-3v-3" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round" />
      )}
    </svg>
  );
}
