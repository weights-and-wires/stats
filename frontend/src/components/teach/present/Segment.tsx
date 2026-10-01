import { useEffect, useRef, useState } from "react";

/**
 * One slide's stretch of the lecture video, played in place of the slide. It
 * stops at the section's end and hands back to the slide.
 *
 * The slide's picture sits behind the video until the first frame paints. It's
 * a plain image rather than the video's `poster`: the video loads with CORS for
 * its captions, and a poster would too, which fails on the copy of the picture
 * the browser cached for the slide without CORS.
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
  const [failed, setFailed] = useState(false);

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

  return (
    <div className="absolute inset-0 bg-black">
      {failed ? (
        <div className="flex h-full items-center justify-center p-6 text-center text-[14px] text-white/80">
          The video didn't load. Press V or Esc to go back to the slide.
        </div>
      ) : (
        <>
          {poster && <img src={poster} alt="" className="absolute inset-0 h-full w-full object-contain" draggable={false} />}
          <video
            ref={video}
            className="relative h-full w-full"
            controls
            playsInline
            preload="auto"
            crossOrigin="anonymous"
            onTimeUpdate={() => {
              if (video.current && video.current.currentTime >= end) {
                video.current.pause();
                onDone();
              }
            }}
            onEnded={onDone}
            onError={() => setFailed(true)}
          >
            <source src={src} type="video/mp4" onError={() => setFailed(true)} />
            {captions && <track kind="captions" src={captions} srcLang="en" label="English" default />}
          </video>
        </>
      )}
    </div>
  );
}

