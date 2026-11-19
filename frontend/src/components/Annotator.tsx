import { useCallback, useEffect, useLayoutEffect, useRef, useState, type MouseEvent, type ReactNode } from "react";
import { createPortal } from "react-dom";

import { anchor, buildIndex, describe, rangeFor, skipped, type Selector, type TextIndex } from "../lib/anchoring";
import {
  ANNOTATION_COLORS,
  annotationApi,
  COLOR_LABEL,
  NOTE_MAX,
  type Annotation,
  type AnnotationColor,
  type AnnotationEdit,
  type AnnotationStyle,
} from "../lib/annotations";
import type { Tier } from "../lib/api";
import { useAuth } from "../lib/auth";
import { TIER_LABEL } from "./TierSwitch";

/**
 * A signed-in reader's highlights, underlines, and notes on one tier of a
 * chapter, private to their account.
 *
 * Selecting text inside the wrapped part of the page pops up a toolbar: a
 * colour to highlight or underline in, or a note. Clicking a highlight opens
 * it to change its colour or style, edit its note, or delete it. A note shows
 * as a small marker at the end of its passage, and the notes panel lists them
 * all in reading order.
 *
 * The highlights are painted with the CSS Custom Highlight API, which colours
 * a `Range` without touching the DOM. That matters here: the chapter body is
 * React's, the formulas are KaTeX's, and the diagrams and demos are their
 * libraries'. Wrapping passages in `<mark>` elements would split text nodes
 * those owners expect to find again, so React's next render of the body
 * would throw or quietly drop the marks, and a passage that crosses a formula
 * or a paragraph would need a mark per piece. A highlight range is just
 * painted over whatever is there. When the DOM does change, say on a change
 * of level or when a hint is revealed, a MutationObserver re-anchors every
 * annotation from its stored text. A browser without the API gets the same
 * colours drawn as boxes behind the text.
 *
 * Signed out, it renders its children and nothing else.
 */

type Pending =
  | { mode: "pick"; selector: Selector; range: Range }
  | { mode: "note"; selector: Selector; range: Range; color: AnnotationColor };

type Placed = { annotation: Annotation; range: Range | null; start: number };

type Box = { left: number; top: number; width: number; height: number };

const SUPPORTED = typeof CSS !== "undefined" && "highlights" in CSS && typeof Highlight !== "undefined";

const STYLES: AnnotationStyle[] = ["highlight", "underline"];
const NAMES = STYLES.flatMap((style) => ANNOTATION_COLORS.map((color) => highlightName(style, color)));
const FOCUS = "ann-focus";
const STYLE_KEY = "stats.annotate.style";
const COLOR_KEY = "stats.annotate.color";

/** Clicks on these do what they do, rather than opening a highlight under them. */
const INTERACTIVE =
  "a, button, input, select, textarea, label, summary, [role='button'], [role='tab'], .demo, .mermaid-wrap, [data-annotate-skip]";

function highlightName(style: AnnotationStyle, color: AnnotationColor): string {
  return `ann-${style}-${color}`;
}

function remembered<T extends string>(key: string, allowed: readonly T[], fallback: T): T {
  try {
    const value = window.localStorage.getItem(key);
    return value && (allowed as readonly string[]).includes(value) ? (value as T) : fallback;
  } catch {
    return fallback;
  }
}

function remember(key: string, value: string): void {
  try {
    window.localStorage.setItem(key, value);
  } catch {
    // Without storage the toolbar starts from yellow highlight each time.
  }
}

/** The boxes of a range's text, without the boxes of the elements it crosses. */
function textRects(index: TextIndex, range: Range): DOMRect[] {
  const first = index.position.get(range.startContainer as Text);
  const last = index.position.get(range.endContainer as Text);
  if (first === undefined || last === undefined) return Array.from(range.getClientRects());
  const rects: DOMRect[] = [];
  const piece = document.createRange();
  for (let i = first; i <= last; i++) {
    const node = index.nodes[i];
    piece.setStart(node, i === first ? range.startOffset : 0);
    piece.setEnd(node, i === last ? range.endOffset : node.data.length);
    for (const rect of piece.getClientRects()) if (rect.width > 0.5 && rect.height > 0.5) rects.push(rect);
  }
  return rects;
}

function coarsePointer(): boolean {
  return typeof window.matchMedia === "function" && window.matchMedia("(pointer: coarse)").matches;
}

export default function Annotator({ slug, tier, children }: { slug: string; tier: Tier; children: ReactNode }) {
  const { user } = useAuth();
  const userId = user?.id ?? null;
  const root = useRef<HTMLDivElement>(null);
  const [items, setItems] = useState<Annotation[]>([]);
  const [placed, setPlaced] = useState<Placed[]>([]);
  const [boxes, setBoxes] = useState<Map<number, Box[]>>(new Map());
  const [pending, setPending] = useState<Pending | null>(null);
  const [openId, setOpenId] = useState<number | null>(null);
  const [panel, setPanel] = useState(false);
  const [focusId, setFocusId] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [style, setStyle] = useState<AnnotationStyle>(() => remembered(STYLE_KEY, STYLES, "highlight"));
  const [color, setColor] = useState<AnnotationColor>(() => remembered(COLOR_KEY, ANNOTATION_COLORS, "yellow"));
  const index = useRef<TextIndex | null>(null);
  const placedRef = useRef<Placed[]>([]);
  const refreshed = useRef<Set<number>>(new Set());

  // This reader's annotations on this tier. Signed out, or signed in as
  // someone else, the last reader's are gone before anything is drawn.
  useEffect(() => {
    setItems([]);
    setPending(null);
    setOpenId(null);
    setError(null);
    if (userId === null) return;
    let live = true;
    annotationApi
      .list(slug, tier)
      .then((body) => live && setItems(body.annotations))
      .catch(() => live && setError("Your highlights and notes didn't load."));
    return () => {
      live = false;
    };
  }, [userId, slug, tier]);

  // Find every annotation in the text as it is now.
  const place = useCallback(() => {
    const node = root.current;
    if (!node) return;
    // Nothing to find: skip indexing the chapter, and the render.
    if (items.length === 0) {
      index.current = null;
      if (placedRef.current.length > 0) {
        placedRef.current = [];
        setPlaced([]);
      }
      return;
    }
    const built = buildIndex(node);
    index.current = built;
    const next: Placed[] = items.map((annotation) => {
      const found = anchor(built, annotation);
      const range = found ? rangeFor(built, found.start, found.end) : null;
      // Found after an edit to the text: store where it is now, once, so the
      // next search is an exact one.
      if (found && range && !found.exact && !refreshed.current.has(annotation.id)) {
        refreshed.current.add(annotation.id);
        const quote = built.text.slice(found.start, found.end);
        annotationApi
          .update(annotation.id, {
            quote,
            prefix: built.text.slice(Math.max(0, found.start - 32), found.start),
            suffix: built.text.slice(found.end, found.end + 32),
            pos: found.start,
          })
          .catch(() => undefined);
      }
      return { annotation, range, start: found && range ? found.start : Number.POSITIVE_INFINITY };
    });
    next.sort((a, b) => a.start - b.start || a.annotation.pos - b.annotation.pos || a.annotation.id - b.annotation.id);
    placedRef.current = next;
    setPlaced(next);
  }, [items]);

  useLayoutEffect(() => {
    place();
  }, [place]);

  // The body changes under us: a new level, a hint revealed, a demo loaded.
  // Changes inside the parts the index leaves out, the markers among them,
  // don't move any text, so they don't count.
  useEffect(() => {
    const node = root.current;
    if (!node || userId === null || items.length === 0) return;
    let timer = 0;
    const observer = new MutationObserver((records) => {
      if (records.every((record) => skipped(record.target))) return;
      window.clearTimeout(timer);
      timer = window.setTimeout(place, 120);
    });
    observer.observe(node, { childList: true, subtree: true, characterData: true });
    return () => {
      observer.disconnect();
      window.clearTimeout(timer);
    };
  }, [place, userId, items.length]);

  // Paint the highlights.
  useEffect(() => {
    if (!SUPPORTED) return;
    const groups = new Map<string, Range[]>();
    for (const { annotation, range } of placed) {
      if (!range) continue;
      const name = highlightName(annotation.style, annotation.color);
      groups.set(name, [...(groups.get(name) ?? []), range]);
    }
    for (const [name, ranges] of groups) CSS.highlights.set(name, new Highlight(...ranges));
    const focused = placed.find((entry) => entry.annotation.id === focusId)?.range;
    if (focused) {
      const flash = new Highlight(focused);
      flash.priority = 1;
      CSS.highlights.set(FOCUS, flash);
    }
    return () => {
      for (const name of [...NAMES, FOCUS]) CSS.highlights.delete(name);
    };
  }, [placed, focusId]);

  // Where the note markers go, and in a browser without the highlight API,
  // the boxes drawn behind the text. Relative to the wrapper, so they scroll
  // with the text and only a change of layout moves them.
  const layout = useCallback(() => {
    const node = root.current;
    const built = index.current;
    if (!node || !built) {
      setBoxes((current) => (current.size === 0 ? current : new Map()));
      return;
    }
    const origin = node.getBoundingClientRect();
    const next = new Map<number, Box[]>();
    for (const { annotation, range } of placedRef.current) {
      if (!range || (SUPPORTED && !annotation.note)) continue;
      next.set(
        annotation.id,
        textRects(built, range).map((rect) => ({
          left: rect.left - origin.left,
          top: rect.top - origin.top,
          width: rect.width,
          height: rect.height,
        })),
      );
    }
    setBoxes((current) => (current.size === 0 && next.size === 0 ? current : next));
  }, []);

  useLayoutEffect(() => {
    layout();
  }, [placed, layout]);

  useEffect(() => {
    const node = root.current;
    if (!node || userId === null) return;
    let frame = 0;
    const later = () => {
      cancelAnimationFrame(frame);
      frame = requestAnimationFrame(layout);
    };
    const observer = new ResizeObserver(later);
    observer.observe(node);
    window.addEventListener("resize", later);
    return () => {
      cancelAnimationFrame(frame);
      observer.disconnect();
      window.removeEventListener("resize", later);
    };
  }, [layout, userId]);

  // Selecting text offers the toolbar. With a mouse, once the button is up;
  // on a touch screen, once the handles have stopped moving.
  useEffect(() => {
    if (userId === null) return;
    let timer = 0;
    let dragging = false;
    const clear = () => setPending((current) => (current?.mode === "note" ? current : null));
    const check = () => {
      const node = root.current;
      const selection = window.getSelection();
      if (!node || !selection || selection.rangeCount === 0 || selection.isCollapsed) return clear();
      const range = selection.getRangeAt(0);
      if (!node.contains(range.startContainer) || !node.contains(range.endContainer)) return clear();
      if (skipped(range.commonAncestorContainer)) return clear();
      const described = describe(buildIndex(node), range);
      if (!described) return clear();
      setOpenId(null);
      setPending((current) =>
        current?.mode === "note" ? current : { mode: "pick", selector: described.selector, range: range.cloneRange() },
      );
    };
    const onChange = () => {
      window.clearTimeout(timer);
      if (!dragging) timer = window.setTimeout(check, coarsePointer() ? 350 : 150);
    };
    const onDown = (event: PointerEvent) => {
      if (event.pointerType === "mouse" && event.button === 0 && root.current?.contains(event.target as Node)) dragging = true;
    };
    const onUp = () => {
      if (!dragging) return;
      dragging = false;
      window.clearTimeout(timer);
      timer = window.setTimeout(check, 10);
    };
    document.addEventListener("selectionchange", onChange);
    document.addEventListener("pointerdown", onDown);
    document.addEventListener("pointerup", onUp);
    document.addEventListener("pointercancel", onUp);
    return () => {
      window.clearTimeout(timer);
      document.removeEventListener("selectionchange", onChange);
      document.removeEventListener("pointerdown", onDown);
      document.removeEventListener("pointerup", onUp);
      document.removeEventListener("pointercancel", onUp);
    };
  }, [userId]);

  useEffect(() => {
    if (!pending && openId === null && !panel) return;
    function onKey(event: KeyboardEvent) {
      if (event.key !== "Escape") return;
      if (pending || openId !== null) {
        setPending(null);
        setOpenId(null);
      } else {
        setPanel(false);
      }
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [pending, openId, panel]);

  useEffect(() => {
    if (focusId === null) return;
    const timer = window.setTimeout(() => setFocusId(null), 1600);
    return () => window.clearTimeout(timer);
  }, [focusId]);

  /** The annotation under a point, the shortest when several overlap. */
  function hit(x: number, y: number): Annotation | null {
    const built = index.current;
    if (!built) return null;
    let best: Annotation | null = null;
    for (const { annotation, range } of placedRef.current) {
      if (!range) continue;
      const inside = textRects(built, range).some(
        (rect) => x >= rect.left - 1 && x <= rect.right + 1 && y >= rect.top - 1 && y <= rect.bottom + 1,
      );
      if (inside && (!best || annotation.quote.length < best.quote.length)) best = annotation;
    }
    return best;
  }

  function onClick(event: MouseEvent) {
    if (userId === null || placedRef.current.length === 0) return;
    const selection = window.getSelection();
    if (selection && !selection.isCollapsed) return;
    if ((event.target as Element).closest?.(INTERACTIVE)) return;
    const found = hit(event.clientX, event.clientY);
    if (!found) return;
    setPending(null);
    setOpenId(found.id);
  }

  async function create(selector: Selector, chosen: AnnotationColor, how: AnnotationStyle, note = "") {
    setError(null);
    try {
      const made = await annotationApi.create({ ...selector, chapter_slug: slug, tier, color: chosen, style: how, note });
      setItems((current) => [...current, made]);
      setPending(null);
      window.getSelection()?.removeAllRanges();
    } catch (failure) {
      setError(failure instanceof Error ? failure.message : "That didn't save.");
    }
  }

  async function update(id: number, change: AnnotationEdit) {
    setError(null);
    const before = items;
    setItems((current) => current.map((entry) => (entry.id === id ? { ...entry, ...change } : entry)));
    try {
      const saved = await annotationApi.update(id, change);
      setItems((current) => current.map((entry) => (entry.id === id ? saved : entry)));
    } catch (failure) {
      setItems(before);
      setError(failure instanceof Error ? failure.message : "That didn't save.");
    }
  }

  async function remove(id: number) {
    setError(null);
    try {
      await annotationApi.remove(id);
      setItems((current) => current.filter((entry) => entry.id !== id));
      setOpenId((current) => (current === id ? null : current));
    } catch (failure) {
      setError(failure instanceof Error ? failure.message : "That didn't delete.");
    }
  }

  function pickColor(chosen: AnnotationColor) {
    setColor(chosen);
    remember(COLOR_KEY, chosen);
  }

  function pickStyle(chosen: AnnotationStyle) {
    setStyle(chosen);
    remember(STYLE_KEY, chosen);
  }

  function jump(entry: Placed) {
    if (!entry.range) return;
    const target = entry.range.startContainer.parentElement;
    target?.scrollIntoView({ behavior: "smooth", block: "center" });
    setFocusId(entry.annotation.id);
    if (!window.matchMedia("(min-width: 1024px)").matches) setPanel(false);
  }

  const open = placed.find((entry) => entry.annotation.id === openId) ?? null;
  const signedIn = userId !== null;

  return (
    <div ref={root} className={`relative ${signedIn && !SUPPORTED ? "isolate" : ""}`} onClick={onClick}>
      {children}

      {signedIn && (
        <div data-annotate-skip className="pointer-events-none absolute inset-0 print:hidden">
          {!SUPPORTED &&
            placed.map(({ annotation }) =>
              (boxes.get(annotation.id) ?? []).map((box, i) => (
                <span
                  key={`${annotation.id}-${i}`}
                  className={`ann-box ann-box-${annotation.style}`}
                  style={{
                    left: box.left,
                    top: box.top,
                    width: box.width,
                    height: box.height,
                    ["--ann" as string]: `var(--ann-${annotation.color})`,
                    ["--ann-bg" as string]: `var(--ann-${annotation.color}-bg)`,
                  }}
                />
              )),
            )}
          {placed.map(({ annotation }) => {
            const rects = boxes.get(annotation.id);
            const last = rects?.[rects.length - 1];
            if (!annotation.note || !last) return null;
            return (
              <button
                key={annotation.id}
                type="button"
                className="ann-marker pointer-events-auto"
                style={{ left: last.left + last.width - 1, top: last.top - 5, ["--ann" as string]: `var(--ann-${annotation.color})` }}
                aria-label={`Your note: ${annotation.note}`}
                title={annotation.note}
                onClick={(event) => {
                  event.stopPropagation();
                  setPending(null);
                  setOpenId(annotation.id);
                }}
              />
            );
          })}
        </div>
      )}

      {signedIn &&
        createPortal(
          <div className="print:hidden" data-annotate-skip>
            {pending && (
              <Floating range={pending.range} prefer={coarsePointer() ? "below" : "above"}>
                {pending.mode === "pick" ? (
                  <Toolbar
                    style={style}
                    onStyle={pickStyle}
                    onColor={(chosen) => {
                      pickColor(chosen);
                      void create(pending.selector, chosen, style);
                    }}
                    onNote={() => setPending({ ...pending, mode: "note", color })}
                  />
                ) : (
                  <NoteEditor
                    initial=""
                    color={pending.color}
                    onCancel={() => setPending(null)}
                    onSave={(note) => void create(pending.selector, pending.color, style, note)}
                  />
                )}
              </Floating>
            )}

            {open?.range && (
              <Floating range={open.range} prefer="below" onDismiss={() => setOpenId(null)}>
                <Editor
                  key={open.annotation.id}
                  annotation={open.annotation}
                  onChange={(change) => void update(open.annotation.id, change)}
                  onDelete={() => void remove(open.annotation.id)}
                  onClose={() => setOpenId(null)}
                />
              </Floating>
            )}

            {error && (
              <div role="alert" className="fixed bottom-20 right-4 z-[55] max-w-xs rounded-lg bg-raise px-3 py-2 text-[13px] text-bad shadow-[var(--shadow),inset_0_0_0_1px_var(--rule)]">
                {error}
                <button type="button" className="ml-2 text-ink-3 underline" onClick={() => setError(null)}>
                  Dismiss
                </button>
              </div>
            )}

            <button
              type="button"
              onClick={() => setPanel((v) => !v)}
              aria-expanded={panel}
              aria-controls="annotation-panel"
              className="ann-toggle fixed bottom-4 right-4 z-30 flex items-center gap-1.5 rounded-full bg-raise px-3.5 py-2 text-[13px] font-medium text-ink-2 shadow-[var(--shadow),inset_0_0_0_1px_var(--rule-strong)] hover:text-ink"
              title="Your highlights and notes on this level of the chapter. Only you can see them."
            >
              <NoteIcon />
              Notes
              {items.length > 0 && <span className="tabular-nums text-ink-4">{items.length}</span>}
            </button>

            {panel && (
              <Panel
                tier={tier}
                placed={placed}
                onJump={jump}
                onOpen={(entry) => {
                  jump(entry);
                  setOpenId(entry.annotation.id);
                }}
                onDelete={(id) => void remove(id)}
                onClose={() => setPanel(false)}
              />
            )}
          </div>,
          document.body,
        )}
    </div>
  );
}

/**
 * A box fixed beside a range: above it with a mouse, below it on a touch
 * screen, where the system's own copy menu sits above. It follows the range
 * as the page scrolls, and hides while the range is out of view.
 */
function Floating({
  range,
  prefer,
  onDismiss,
  children,
}: {
  range: Range;
  prefer: "above" | "below";
  onDismiss?: () => void;
  children: ReactNode;
}) {
  const box = useRef<HTMLDivElement>(null);
  const [, setTick] = useState(0);

  useEffect(() => {
    let frame = 0;
    const move = () => {
      cancelAnimationFrame(frame);
      frame = requestAnimationFrame(() => setTick((n) => n + 1));
    };
    window.addEventListener("scroll", move, true);
    window.addEventListener("resize", move);
    return () => {
      cancelAnimationFrame(frame);
      window.removeEventListener("scroll", move, true);
      window.removeEventListener("resize", move);
    };
  }, []);

  useEffect(() => {
    if (!onDismiss) return;
    const dismiss = onDismiss;
    function onPointer(event: PointerEvent) {
      const target = event.target as Element | null;
      if (box.current?.contains(target) || target?.closest?.(".ann-marker")) return;
      dismiss();
    }
    // A tick later, so the click that opened it doesn't close it.
    const timer = window.setTimeout(() => document.addEventListener("pointerdown", onPointer), 0);
    return () => {
      window.clearTimeout(timer);
      document.removeEventListener("pointerdown", onPointer);
    };
  }, [onDismiss]);

  useLayoutEffect(() => {
    const node = box.current;
    if (!node) return;
    const rects = Array.from(range.getClientRects()).filter((rect) => rect.width > 0 || rect.height > 0);
    const bounds = range.getBoundingClientRect();
    const first = rects[0] ?? bounds;
    const last = rects[rects.length - 1] ?? bounds;
    const width = node.offsetWidth;
    const height = node.offsetHeight;
    const top = 56; // Below the reader's sticky bar.
    const above = first.top - height - 8;
    const below = last.bottom + 8;
    let y = prefer === "above" ? (above >= top ? above : below) : below + height <= window.innerHeight - 8 ? below : above;
    const offscreen = last.bottom < top || first.top > window.innerHeight;
    y = Math.max(8, Math.min(y, window.innerHeight - height - 8));
    const anchorX = prefer === "above" || rects.length < 2 ? bounds.left + bounds.width / 2 : last.right;
    const x = Math.max(8, Math.min(anchorX - width / 2, window.innerWidth - width - 8));
    node.style.left = `${Math.round(x)}px`;
    node.style.top = `${Math.round(y)}px`;
    node.style.visibility = offscreen ? "hidden" : "visible";
  });

  return (
    <div
      ref={box}
      className="fade-in fixed z-[55]"
      style={{ left: 0, top: 0, visibility: "hidden" }}
      // Keep the reader's selection while they use the toolbar.
      onPointerDown={(event) => {
        if (!(event.target as Element).closest("textarea, input")) event.preventDefault();
      }}
    >
      {children}
    </div>
  );
}

function Toolbar({
  style,
  onStyle,
  onColor,
  onNote,
}: {
  style: AnnotationStyle;
  onStyle: (style: AnnotationStyle) => void;
  onColor: (color: AnnotationColor) => void;
  onNote: () => void;
}) {
  return (
    <div role="toolbar" aria-label="Highlight or note the selected text" className="ann-panel flex items-center gap-1 p-1">
      <StyleSwitch style={style} onStyle={onStyle} />
      <span className="mx-0.5 h-5 w-px bg-rule" aria-hidden />
      {ANNOTATION_COLORS.map((color) => (
        <Swatch key={color} color={color} style={style} onClick={() => onColor(color)} label={`${style === "highlight" ? "Highlight" : "Underline"} in ${COLOR_LABEL[color].toLowerCase()}`} />
      ))}
      <span className="mx-0.5 h-5 w-px bg-rule" aria-hidden />
      <button type="button" onClick={onNote} className="ann-tool gap-1 px-2! text-[12.5px] font-medium" title="Highlight and add a note">
        <NoteIcon />
        Note
      </button>
    </div>
  );
}

function StyleSwitch({ style, onStyle }: { style: AnnotationStyle; onStyle: (style: AnnotationStyle) => void }) {
  return (
    <>
      <button
        type="button"
        className="ann-tool"
        aria-pressed={style === "highlight"}
        onClick={() => onStyle("highlight")}
        title="Highlight"
        aria-label="Highlight"
      >
        <span className="rounded-[3px] bg-[var(--ann-yellow-bg)] px-1 font-serif text-[13px] font-semibold leading-none">A</span>
      </button>
      <button
        type="button"
        className="ann-tool"
        aria-pressed={style === "underline"}
        onClick={() => onStyle("underline")}
        title="Underline"
        aria-label="Underline"
      >
        <span className="font-serif text-[13px] font-semibold leading-none underline decoration-2 underline-offset-2">U</span>
      </button>
    </>
  );
}

function Swatch({
  color,
  style,
  label,
  pressed,
  onClick,
}: {
  color: AnnotationColor;
  style: AnnotationStyle;
  label: string;
  pressed?: boolean;
  onClick: () => void;
}) {
  return (
    <button type="button" className="ann-tool" onClick={onClick} aria-label={label} title={label} aria-pressed={pressed}>
      <span
        className={`ann-swatch ann-swatch-${style}`}
        style={{ ["--ann" as string]: `var(--ann-${color})`, ["--ann-bg" as string]: `var(--ann-${color}-bg)` }}
      />
    </button>
  );
}

function NoteEditor({
  initial,
  color,
  onSave,
  onCancel,
}: {
  initial: string;
  color: AnnotationColor;
  onSave: (note: string) => void;
  onCancel: () => void;
}) {
  const [text, setText] = useState(initial);
  const field = useRef<HTMLTextAreaElement>(null);
  useEffect(() => {
    field.current?.focus({ preventScroll: true });
  }, []);
  return (
    <form
      className="ann-panel w-[min(20rem,calc(100vw-16px))] p-2"
      style={{ ["--ann" as string]: `var(--ann-${color})` }}
      onSubmit={(event) => {
        event.preventDefault();
        onSave(text.trim());
      }}
    >
      <label className="sr-only" htmlFor="annotation-note">
        Your note
      </label>
      <textarea
        id="annotation-note"
        ref={field}
        value={text}
        maxLength={NOTE_MAX}
        rows={3}
        placeholder="Your note. Only you can see it."
        onChange={(event) => setText(event.target.value)}
        onKeyDown={(event) => {
          if (event.key === "Enter" && (event.metaKey || event.ctrlKey)) {
            event.preventDefault();
            onSave(text.trim());
          }
          if (event.key === "Escape") {
            event.stopPropagation();
            onCancel();
          }
        }}
        className="field block w-full resize-y border-l-4! border-l-[var(--ann)]! text-[14px]"
      />
      <div className="mt-2 flex justify-end gap-2">
        <button type="button" className="btn btn-ghost min-h-8!" onClick={onCancel}>
          Cancel
        </button>
        <button type="submit" className="btn btn-primary min-h-8!">
          Save
        </button>
      </div>
    </form>
  );
}

/** An annotation opened from the page: its colour, its style, its note, and delete. */
function Editor({
  annotation,
  onChange,
  onDelete,
  onClose,
}: {
  annotation: Annotation;
  onChange: (change: AnnotationEdit) => void;
  onDelete: () => void;
  onClose: () => void;
}) {
  const [editing, setEditing] = useState(false);
  return (
    <div role="dialog" aria-label="Your highlight" className="ann-panel w-[min(20rem,calc(100vw-16px))] p-1.5">
      <div className="flex items-center gap-1">
        <StyleSwitch style={annotation.style} onStyle={(style) => onChange({ style })} />
        <span className="mx-0.5 h-5 w-px bg-rule" aria-hidden />
        {ANNOTATION_COLORS.map((color) => (
          <Swatch
            key={color}
            color={color}
            style={annotation.style}
            pressed={annotation.color === color}
            label={COLOR_LABEL[color]}
            onClick={() => onChange({ color })}
          />
        ))}
        <button type="button" className="ann-tool ml-auto" onClick={onClose} aria-label="Close" title="Close">
          <span aria-hidden className="text-[16px] leading-none text-ink-3">×</span>
        </button>
      </div>
      {editing ? (
        <div className="mt-1.5">
          <NoteEditor
            initial={annotation.note}
            color={annotation.color}
            onCancel={() => setEditing(false)}
            onSave={(note) => {
              onChange({ note });
              setEditing(false);
            }}
          />
        </div>
      ) : (
        <>
          {annotation.note && (
            <p className="mt-1.5 max-h-48 overflow-y-auto whitespace-pre-wrap border-l-4 border-[var(--ann)] px-2.5 py-1 text-[14px] leading-snug text-ink-2" style={{ ["--ann" as string]: `var(--ann-${annotation.color})` }}>
              {annotation.note}
            </p>
          )}
          <div className="mt-1.5 flex items-center gap-1 border-t border-rule pt-1.5">
            <button type="button" className="btn btn-ghost min-h-8! px-2! text-[12.5px]" onClick={() => setEditing(true)}>
              <NoteIcon />
              {annotation.note ? "Edit note" : "Add note"}
            </button>
            <button type="button" className="btn btn-ghost ml-auto min-h-8! px-2! text-[12.5px] text-bad!" onClick={onDelete}>
              Delete
            </button>
          </div>
        </>
      )}
    </div>
  );
}

/** Every annotation on this level of the chapter, in reading order, then the ones the text no longer has. */
function Panel({
  tier,
  placed,
  onJump,
  onOpen,
  onDelete,
  onClose,
}: {
  tier: Tier;
  placed: Placed[];
  onJump: (entry: Placed) => void;
  onOpen: (entry: Placed) => void;
  onDelete: (id: number) => void;
  onClose: () => void;
}) {
  const found = placed.filter((entry) => entry.range);
  const lost = placed.filter((entry) => !entry.range);
  return (
    <aside
      id="annotation-panel"
      aria-label="Your highlights and notes"
      className="fade-in fixed inset-y-0 right-0 z-50 flex w-[22rem] max-w-[92vw] flex-col border-l border-rule bg-chrome shadow-[var(--shadow)]"
    >
      <div className="flex items-start gap-2 border-b border-rule px-4 py-3">
        <div className="min-w-0 flex-1">
          <p className="text-[14px] font-semibold text-ink">Your highlights and notes</p>
          <p className="mt-0.5 text-[12.5px] text-ink-3">
            {TIER_LABEL[tier]} level · only you can see these
          </p>
        </div>
        <button type="button" className="btn btn-ghost min-h-8! px-2!" onClick={onClose} aria-label="Close the notes">
          ×
        </button>
      </div>
      <div className="min-h-0 flex-1 overflow-y-auto px-3 py-3">
        {placed.length === 0 && (
          <p className="px-1 text-[13.5px] leading-snug text-ink-3">
            Select any text in the chapter to highlight it, underline it, or add a note. They are kept with your account,
            and only you can see them.
          </p>
        )}
        <ul className="space-y-2">
          {found.map((entry) => (
            <li key={entry.annotation.id}>
              <Item entry={entry} onJump={() => onJump(entry)} onOpen={() => onOpen(entry)} />
            </li>
          ))}
        </ul>
        {lost.length > 0 && (
          <>
            <p className="mt-5 px-1 text-[12px] font-semibold text-ink-3">Couldn't find these passages</p>
            <p className="mt-0.5 px-1 text-[12px] leading-snug text-ink-4">
              The text may have changed, or the passage is in a part that is closed, such as a hidden answer.
            </p>
            <ul className="mt-2 space-y-2">
              {lost.map((entry) => (
                <li key={entry.annotation.id}>
                  <Item entry={entry} onDelete={() => onDelete(entry.annotation.id)} />
                </li>
              ))}
            </ul>
          </>
        )}
      </div>
    </aside>
  );
}

function Item({
  entry,
  onJump,
  onOpen,
  onDelete,
}: {
  entry: Placed;
  onJump?: () => void;
  onOpen?: () => void;
  onDelete?: () => void;
}) {
  const { annotation } = entry;
  const tone = { ["--ann" as string]: `var(--ann-${annotation.color})`, ["--ann-bg" as string]: `var(--ann-${annotation.color}-bg)` };
  return (
    <div className="rounded-lg bg-raise p-2.5 shadow-[inset_0_0_0_1px_var(--rule)]" style={tone}>
      <button
        type="button"
        onClick={onJump}
        disabled={!onJump}
        className="block w-full text-left disabled:cursor-default"
        title={onJump ? "Go to this passage" : undefined}
      >
        <span
          className={`line-clamp-3 font-serif text-[14px] leading-snug text-ink-2 ${
            annotation.style === "underline" ? "underline decoration-[var(--ann)] decoration-2 underline-offset-2" : "bg-[var(--ann-bg)]"
          }`}
        >
          {annotation.quote}
        </span>
      </button>
      {annotation.note && <p className="mt-1.5 whitespace-pre-wrap text-[13px] leading-snug text-ink">{annotation.note}</p>}
      <div className="mt-1 flex justify-end gap-1">
        {onOpen && (
          <button type="button" className="text-[12px] text-accent hover:underline" onClick={onOpen}>
            Edit
          </button>
        )}
        {onDelete && (
          <button type="button" className="text-[12px] text-bad hover:underline" onClick={onDelete}>
            Delete
          </button>
        )}
      </div>
    </div>
  );
}

function NoteIcon() {
  return (
    <svg width="14" height="14" viewBox="0 0 16 16" fill="none" aria-hidden>
      <path d="M3 2.75h10v7.5l-3.25 3H3z" stroke="currentColor" strokeWidth="1.3" strokeLinejoin="round" />
      <path d="M5.5 6h5M5.5 8.5h3" stroke="currentColor" strokeWidth="1.3" strokeLinecap="round" />
    </svg>
  );
}
