/**
 * Finding a passage of the rendered chapter again from its text.
 *
 * An annotation is stored as a text-quote selector: the passage (`quote`),
 * up to 32 characters either side of it (`prefix`, `suffix`), and where it
 * started (`pos`). None of that refers to the DOM, so it survives React
 * rendering the page afresh, a new build, and small edits to the chapter.
 *
 * The text searched is the reader's text, built from the DOM's text nodes
 * with runs of white space collapsed to one space. The parts a reader never
 * selects as text are left out: KaTeX's MathML copy of each formula (its
 * visible HTML copy stays in), SVG, which holds the Mermaid diagrams and the
 * demos' axes, the demos themselves, whose numbers change as the reader
 * plays, and anything marked `data-annotate-skip`.
 */

export type Selector = { quote: string; prefix: string; suffix: string; pos: number };

export type TextIndex = {
  /** The reader's text, white space collapsed. */
  text: string;
  /** For each character of `text`, and one past the end, its offset in the raw text. */
  toRaw: Int32Array;
  nodes: Text[];
  /** Where each node starts in the raw text, the nodes' contents run together. */
  starts: number[];
  rawLength: number;
  position: Map<Text, number>;
};

export const CONTEXT = 32;

const SKIP = ".katex-mathml, script, style, svg, textarea, input, select, .demo, .mermaid-wrap, [data-annotate-skip]";
const ZERO_WIDTH = /[​‌‍⁠﻿]/;
const SPACE = /\s/;

/** True for a node the index leaves out, or one inside such a node. */
export function skipped(node: Node | null): boolean {
  const element = node instanceof Element ? node : node?.parentElement;
  return !!element?.closest(SKIP);
}

export function buildIndex(root: HTMLElement): TextIndex {
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT, {
    acceptNode(node) {
      if (node.nodeType === Node.ELEMENT_NODE) {
        return (node as Element).matches(SKIP) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_SKIP;
      }
      return NodeFilter.FILTER_ACCEPT;
    },
  });
  const nodes: Text[] = [];
  const starts: number[] = [];
  const position = new Map<Text, number>();
  const chars: string[] = [];
  const toRaw: number[] = [];
  let raw = 0;
  let space = true; // Leading white space is dropped.
  for (let node = walker.nextNode(); node; node = walker.nextNode()) {
    const text = node as Text;
    const value = text.data;
    position.set(text, nodes.length);
    nodes.push(text);
    starts.push(raw);
    for (let i = 0; i < value.length; i++) {
      const c = value[i];
      if (ZERO_WIDTH.test(c)) continue;
      if (SPACE.test(c)) {
        if (!space) {
          chars.push(" ");
          toRaw.push(raw + i);
          space = true;
        }
      } else {
        chars.push(c);
        toRaw.push(raw + i);
        space = false;
      }
    }
    raw += value.length;
  }
  toRaw.push(raw);
  return { text: chars.join(""), toRaw: Int32Array.from(toRaw), nodes, starts, rawLength: raw, position };
}

/** The raw offset of a boundary point: the text before it that the index holds. */
function rawOffset(index: TextIndex, container: Node, offset: number): number {
  if (container.nodeType === Node.TEXT_NODE) {
    const at = index.position.get(container as Text);
    if (at !== undefined) return index.starts[at] + Math.min(offset, (container as Text).data.length);
  }
  // The first indexed node that starts at or after the point.
  const point = document.createRange();
  point.setStart(container, offset);
  point.collapse(true);
  let lo = 0;
  let hi = index.nodes.length;
  while (lo < hi) {
    const mid = (lo + hi) >> 1;
    if (point.comparePoint(index.nodes[mid], 0) >= 0) hi = mid;
    else lo = mid + 1;
  }
  return lo < index.nodes.length ? index.starts[lo] : index.rawLength;
}

/** The first character of the reader's text at or after a raw offset. */
function fromRaw(index: TextIndex, raw: number): number {
  let lo = 0;
  let hi = index.text.length;
  while (lo < hi) {
    const mid = (lo + hi) >> 1;
    if (index.toRaw[mid] >= raw) hi = mid;
    else lo = mid + 1;
  }
  return lo;
}

/** The node and offset of a raw offset. `end` prefers the end of a node to the start of the next. */
function point(index: TextIndex, raw: number, end: boolean): [Text, number] | null {
  const { nodes, starts } = index;
  if (nodes.length === 0) return null;
  let lo = 0;
  let hi = nodes.length - 1;
  while (lo < hi) {
    const mid = (lo + hi + 1) >> 1;
    if (end ? starts[mid] < raw : starts[mid] <= raw) lo = mid;
    else hi = mid - 1;
  }
  return [nodes[lo], Math.max(0, Math.min(raw - starts[lo], nodes[lo].data.length))];
}

/** A DOM range over characters `[start, end)` of the reader's text. */
export function rangeFor(index: TextIndex, start: number, end: number): Range | null {
  if (end <= start || end > index.text.length) return null;
  const from = point(index, index.toRaw[start], false);
  const to = point(index, index.toRaw[end - 1] + 1, true);
  if (!from || !to) return null;
  const range = document.createRange();
  range.setStart(from[0], from[1]);
  range.setEnd(to[0], to[1]);
  return range;
}

/**
 * The selector for a range the reader selected, widened to whole formulas,
 * with white space at either end left off. Null when it holds no text.
 */
export function describe(index: TextIndex, selected: Range): { selector: Selector; start: number; end: number } | null {
  const range = selected.cloneRange();
  const startMath = (range.startContainer instanceof Element ? range.startContainer : range.startContainer.parentElement)?.closest(".katex");
  const endMath = (range.endContainer instanceof Element ? range.endContainer : range.endContainer.parentElement)?.closest(".katex");
  if (startMath) range.setStartBefore(startMath);
  if (endMath) range.setEndAfter(endMath);
  let start = fromRaw(index, rawOffset(index, range.startContainer, range.startOffset));
  let end = fromRaw(index, rawOffset(index, range.endContainer, range.endOffset));
  const { text } = index;
  while (start < end && text[start] === " ") start++;
  while (end > start && text[end - 1] === " ") end--;
  if (end <= start) return null;
  return {
    selector: {
      quote: text.slice(start, end),
      prefix: text.slice(Math.max(0, start - CONTEXT), start),
      suffix: text.slice(end, end + CONTEXT),
      pos: start,
    },
    start,
    end,
  };
}

export function normalize(value: string): string {
  return value.replace(/[​‌‍⁠﻿]/g, "").replace(/\s+/g, " ").trim();
}

/** How many characters of `prefix` end right at `at`, and of `suffix` start at `end`. */
function context(text: string, at: number, end: number, prefix: string, suffix: string): number {
  let score = 0;
  for (let i = 1; i <= prefix.length && at - i >= 0 && text[at - i] === prefix[prefix.length - i]; i++) score++;
  for (let i = 0; i < suffix.length && end + i < text.length && text[end + i] === suffix[i]; i++) score++;
  return score;
}

function occurrences(text: string, needle: string, limit = 500): number[] {
  const found: number[] = [];
  if (!needle) return found;
  for (let at = text.indexOf(needle); at !== -1 && found.length < limit; at = text.indexOf(needle, at + 1)) {
    found.push(at);
  }
  return found;
}

export type Anchor = { start: number; end: number; exact: boolean };

/**
 * Where a selector's passage is in the text now.
 *
 * An exact match wins, and among several the one whose surroundings match
 * the stored context best, then the one nearest the stored position. Failing
 * that, the passage may have been edited, so it is looked for between its old
 * surroundings, then between its own first and last few words, as long as the
 * stretch found is about the length it was. Null when neither finds it.
 */
export function anchor(index: TextIndex, selector: Selector): Anchor | null {
  const { text } = index;
  const quote = normalize(selector.quote);
  if (!quote) return null;
  const prefix = selector.prefix.replace(/\s+/g, " ");
  const suffix = selector.suffix.replace(/\s+/g, " ");
  const near = (at: number) => -Math.abs(at - selector.pos) / (text.length + 1);

  const exact = occurrences(text, quote);
  if (exact.length > 0) {
    let best = exact[0];
    let bestScore = -Infinity;
    for (const at of exact) {
      const score = context(text, at, at + quote.length, prefix, suffix) + near(at);
      if (score > bestScore) {
        best = at;
        bestScore = score;
      }
    }
    return { start: best, end: best + quote.length, exact: true };
  }

  const fits = (length: number) => length >= quote.length * 0.5 && length <= quote.length * 1.5 + 10;
  const between = (open: string, close: string, inside: boolean): Anchor | null => {
    let best: Anchor | null = null;
    let bestScore = -Infinity;
    for (const at of occurrences(text, open)) {
      const from = at + open.length;
      const window = text.slice(from, from + Math.ceil(quote.length * 1.5) + 10 + close.length);
      const offset = window.indexOf(close);
      if (offset === -1) continue;
      const start = inside ? at : from;
      const end = inside ? from + offset + close.length : from + offset;
      if (!fits(end - start)) continue;
      const score = near(start);
      if (score > bestScore) {
        best = { start, end, exact: false };
        bestScore = score;
      }
    }
    return best;
  };

  // Between the old surroundings, when there is enough of them to trust.
  const open = prefix.slice(-16);
  const close = suffix.slice(0, 16);
  if (open.trim().length >= 6 && close.trim().length >= 6) {
    const found = between(open, close, false);
    if (found) {
      // Without the white space the surroundings may have kept.
      while (found.start < found.end && text[found.start] === " ") found.start++;
      while (found.end > found.start && text[found.end - 1] === " ") found.end--;
      if (found.end > found.start) return found;
    }
  }
  // Between the passage's own first and last words.
  if (quote.length >= 30) {
    const size = Math.min(24, Math.floor(quote.length / 3));
    const found = between(quote.slice(0, size), quote.slice(-size), true);
    if (found) return found;
  }
  return null;
}
