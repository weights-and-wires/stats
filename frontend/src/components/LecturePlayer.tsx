import { useCallback, useEffect, useMemo, useRef, useState } from "react";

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

/**
 * A lecture video with its captions, a clickable list of its sections, and
 * a playback speed.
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
  const video = useRef<HTMLVideoElement>(null);
  const [current, setCurrent] = useState<string | null>(null);
  const [speed, setSpeed] = useState(1);
  const [failed, setFailed] = useState(false);

  const sections = useMemo(
    () => (only ? lecture.sections.filter((section) => only.includes(section.id)) : lecture.sections),
    [lecture.sections, only],
  );
  const reported = useRef<string | null>(null);

  useEffect(() => {
    if (video.current) video.current.playbackRate = speed;
  }, [speed]);

  const seek = useCallback((section: LectureSection) => {
    const node = video.current;
    if (!node) return;
    node.currentTime = section.start;
    void node.play().catch(() => undefined);
  }, []);

  function onTime() {
    const node = video.current;
    if (!node) return;
    const t = node.currentTime;
    const here = lecture.sections.find((section) => t >= section.start && t < section.end) ?? null;
    // A hidden section is skipped: on to the next visible one, or stop.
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
    const id = here?.id ?? null;
    if (id !== current) setCurrent(id);
    if (here && reported.current !== here.id) {
      reported.current = here.id;
      onSection?.(here);
    }
  }

  const ratio = lecture.video.width && lecture.video.height ? `${lecture.video.width} / ${lecture.video.height}` : "16 / 9";
  const shownDuration = sections.reduce((sum, section) => sum + Math.max(0, section.end - section.start), 0);

  return (
    <div className="overflow-hidden rounded-xl bg-raise shadow-[inset_0_0_0_1px_var(--rule-strong)]">
      <div className="relative bg-black" style={{ aspectRatio: ratio }}>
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
              className="absolute inset-0 h-full w-full"
              controls
              playsInline
              preload="metadata"
              autoPlay={autoPlay}
              crossOrigin="anonymous"
              onTimeUpdate={onTime}
              onLoadedMetadata={() => {
                if (video.current) video.current.playbackRate = speed;
                // A lesson that hides the opening starts at its first visible section.
                const first = sections[0];
                if (only && first && video.current && video.current.currentTime < first.start) {
                  video.current.currentTime = first.start;
                }
              }}
              onError={() => setFailed(true)}
            >
              <source src={lecture.video.src} type="video/mp4" onError={() => setFailed(true)} />
              {lecture.captions && <track kind="captions" src={lecture.captions} srcLang="en" label="English" default />}
            </video>
          </>
        )}
      </div>

      <div className="flex flex-wrap items-center gap-2 border-b border-rule px-3 py-2 text-[12.5px] text-ink-3">
        <span className="min-w-0 flex-1">
          {sections.length} {sections.length === 1 ? "section" : "sections"} · {clock(only ? shownDuration : lecture.video.duration)}
        </span>
        <label className="flex items-center gap-1.5">
          <span>Speed</span>
          <select
            value={speed}
            onChange={(event) => setSpeed(Number(event.target.value))}
            className="rounded-md bg-raise px-1.5 py-1 text-[12.5px] text-ink shadow-[inset_0_0_0_1px_var(--rule-strong)]"
          >
            {SPEEDS.map((value) => (
              <option key={value} value={value}>
                {value}×
              </option>
            ))}
          </select>
        </label>
      </div>

      <ol aria-label="Sections of the lecture" className="max-h-72 overflow-y-auto overscroll-contain py-1">
        {sections.map((section, index) => {
          const active = section.id === current;
          return (
            <li key={section.id}>
              <button
                type="button"
                onClick={() => seek(section)}
                aria-current={active ? "true" : undefined}
                className={`flex w-full items-baseline gap-3 px-3 py-1.5 text-left text-[13.5px] transition-colors ${
                  active
                    ? "bg-[color-mix(in_oklab,var(--tier)_12%,transparent)] text-ink"
                    : "text-ink-2 hover:bg-[color-mix(in_oklab,var(--ink)_5%,transparent)]"
                }`}
              >
                <span className="w-5 shrink-0 text-right text-[12px] tabular-nums text-ink-4">{index + 1}</span>
                <span className="min-w-0 flex-1">
                  <Markdown variant="inline">{section.title}</Markdown>
                </span>
                <span className="shrink-0 text-[12px] tabular-nums text-ink-4">{clock(section.start)}</span>
              </button>
            </li>
          );
        })}
      </ol>
    </div>
  );
}
