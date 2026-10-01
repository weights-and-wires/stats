import { useEffect, useRef, useState } from "react";

/**
 * One slide's stretch of the lecture video, played in place of the slide. It
 * stops at the section's end and hands back to the slide.
 *
 * The slide's picture sits behind the video until the first frame paints. It's
 * a plain image rather than the video's `poster`: the video loads with CORS for
 * its captions, and a poster would too, which fails on the copy of the picture
 * the browser cached for the slide without CORS.
 *
 * The transport is drawn here, not the browser's. A click on the picture
 * pauses, and the bar along the bottom seeks inside this section only. Clicks
 * stay on the clip, so they don't advance the slide.
 */
export default function Segment({
  src,
  captions,
  poster,
  start,
  end,
  onDone,
}: {
  src: string;
  captions: string | null;
  poster: string | null;
  start: number;
  end: number;
  onDone: () => void;
}) {
  const video = useRef<HTMLVideoElement>(null);
  const bar = useRef<HTMLDivElement>(null);
  const [failed, setFailed] = useState(false);
  const [paused, setPaused] = useState(false);
  const [time, setTime] = useState(start);
  const [hover, setHover] = useState(false);
  const [drag, setDrag] = useState(false);
  const dragging = useRef(false);

  useEffect(() => {
    const node = video.current;
    if (!node) return;
    const begin = () => {
      node.currentTime = start;
      void node.play().catch(() => undefined);
    };
    if (node.readyState >= 1) begin();
    else node.addEventListener("loadedmetadata", begin, { once: true });
    return () => node.removeEventListener("loadedmetadata", begin);
  }, [start]);

  const span = Math.max(0.001, end - start);
  const ratio = Math.min(1, Math.max(0, (time - start) / span));
  const show = paused || hover || drag;

  function toggle() {
    const node = video.current;
    if (!node) return;
    if (node.paused) void node.play().catch(() => undefined);
    else node.pause();
  }

  function seekTo(clientX: number) {
    const node = video.current;
    const rect = bar.current?.getBoundingClientRect();
    if (!node || !rect || rect.width === 0) return;
    const next = Math.min(1, Math.max(0, (clientX - rect.left) / rect.width));
    node.currentTime = start + next * (end - start);
    setTime(node.currentTime);
  }

  return (
    <div
      className="absolute inset-0 bg-black"
      onClick={(event) => event.stopPropagation()}
      onMouseEnter={() => setHover(true)}
      onMouseLeave={() => setHover(false)}
    >
      {failed ? (
        <div className="flex h-full items-center justify-center p-6 text-center text-[14px] text-white/80">
          The video didn't load. Press V or Esc to go back to the slide.
        </div>
      ) : (
        <>
          {poster && <img src={poster} alt="" className="absolute inset-0 h-full w-full object-contain" draggable={false} />}
          <video
            ref={video}
            className="lecture-video relative h-full w-full cursor-pointer object-contain"
            playsInline
            preload="auto"
            tabIndex={-1}
            crossOrigin="anonymous"
            onClick={toggle}
            onTimeUpdate={() => {
              const node = video.current;
              if (!node) return;
              setTime(node.currentTime);
              if (node.currentTime >= end) {
                node.pause();
                onDone();
              }
            }}
            onPlay={() => setPaused(false)}
            onPause={() => setPaused(true)}
            onEnded={onDone}
            onError={() => setFailed(true)}
          >
            <source src={src} type="video/mp4" onError={() => setFailed(true)} />
            {captions && <track kind="captions" src={captions} srcLang="en" label="English" default />}
          </video>
          {paused && (
            <span className="pointer-events-none absolute inset-0 z-20 flex items-center justify-center">
              <span className="flex size-14 items-center justify-center rounded-full bg-white/90 text-black shadow-[0_8px_24px_rgb(0_0_0/0.28)]">
                <svg width="20" height="20" viewBox="0 0 14 14" aria-hidden className="translate-x-px">
                  <path d="M4 2.5v9l7.5-4.5z" fill="currentColor" />
                </svg>
              </span>
            </span>
          )}
          {!show && (
            <div className="pointer-events-none absolute inset-x-0 bottom-0 z-20 h-0.5 bg-white/30">
              <div className="h-full bg-white" style={{ width: `${ratio * 100}%` }} />
            </div>
          )}
          <div
            className={`pointer-events-none absolute inset-x-0 bottom-0 z-30 bg-gradient-to-t from-black/80 to-transparent px-3 pt-8 pb-2.5 transition-opacity ${
              show ? "opacity-100" : "opacity-0"
            }`}
          >
            <div className={`flex items-center gap-2 text-white ${show ? "pointer-events-auto" : ""}`}>
              <button
                type="button"
                tabIndex={-1}
                onMouseDown={(event) => event.preventDefault()}
                onClick={toggle}
                aria-label={paused ? "Play" : "Pause"}
                className="flex size-8 shrink-0 items-center justify-center rounded-md hover:bg-white/15"
              >
                {paused ? (
                  <svg width="14" height="14" viewBox="0 0 14 14" aria-hidden className="translate-x-px">
                    <path d="M4 2.5v9l7.5-4.5z" fill="currentColor" />
                  </svg>
                ) : (
                  <svg width="14" height="14" viewBox="0 0 16 16" aria-hidden>
                    <path d="M4.25 3h2.4v10h-2.4zM9.35 3h2.4v10h-2.4z" fill="currentColor" />
                  </svg>
                )}
              </button>
              <div
                ref={bar}
                className="relative flex h-6 min-w-0 flex-1 cursor-pointer items-center"
                onPointerDown={(event) => {
                  event.currentTarget.setPointerCapture(event.pointerId);
                  event.stopPropagation();
                  dragging.current = true;
                  setDrag(true);
                  seekTo(event.clientX);
                }}
                onPointerMove={(event) => {
                  if (dragging.current) seekTo(event.clientX);
                }}
                onPointerUp={() => {
                  dragging.current = false;
                  setDrag(false);
                }}
                onPointerCancel={() => {
                  dragging.current = false;
                  setDrag(false);
                }}
              >
                <div className="relative h-1 w-full rounded-full bg-white/30">
                  <span className="absolute inset-y-0 left-0 rounded-full bg-white" style={{ width: `${ratio * 100}%` }} />
                  <span className="absolute top-1/2 size-3 -translate-x-1/2 -translate-y-1/2 rounded-full bg-white" style={{ left: `${ratio * 100}%` }} />
                </div>
              </div>
              <span className="shrink-0 text-[12px] tabular-nums text-white/85">
                {clipClock(time - start)} / {clipClock(end - start)}
              </span>
            </div>
          </div>
        </>
      )}
    </div>
  );
}

function clipClock(seconds: number): string {
  const total = Math.max(0, Math.round(seconds));
  const m = Math.floor(total / 60);
  const s = String(total % 60).padStart(2, "0");
  return `${m}:${s}`;
}
