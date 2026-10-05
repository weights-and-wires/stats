/**
 * Gives a rendered chapter its shape. Runs after KaTeX and the highlighter, on
 * the flat list of blocks Markdown produces, and:
 *
 * - wraps each `##` section in a <section> that knows its kind and number;
 * - turns `> [!KEY]`, `[!TIP]`, `[!WARNING]`, and `[!QUESTION]` blockquotes
 *   into labelled callouts, setting a question's first line apart from its
 *   answer;
 * - frames display maths;
 * - boxes each `### Worked example`; and
 * - marks defined terms and run-in headings.
 *
 * Ported from the machine learning course's rehypeLesson, so the two sites
 * render the same Markdown the same way.
 *
 * With `{ deep: true }` it renders a "Going deeper" file: each section's id
 * starts `d-` rather than `s-`, its number reads D1, D2, and so on, and it
 * carries `data-deep`, so it can't be mistaken for a core section.
 */

import { CORE_PREFIX, DEEP_PREFIX, KIND_LABEL, isTerm, sectionId, sectionKind, termId } from "./outline";

export type RehypeChapterOptions = { deep?: boolean };

type Text = { type: "text"; value: string };
type Element = {
  type: "element";
  tagName: string;
  properties: Record<string, unknown>;
  children: Node[];
};
type Node = Text | Element | { type: string; children?: Node[]; value?: string };
type Root = { type: "root"; children: Node[] };

const CALLOUT_LABEL: Record<string, string> = {
  KEY: "Key idea",
  TIP: "Tip",
  WARNING: "Watch out",
  QUESTION: "You might ask",
};

function el(tagName: string, properties: Record<string, unknown>, children: Node[]): Element {
  return { type: "element", tagName, properties, children };
}

function isElement(node: Node | undefined, tag?: string): node is Element {
  return !!node && node.type === "element" && (!tag || (node as Element).tagName === tag);
}

function classes(node: Element): string[] {
  const value = node.properties.className;
  return Array.isArray(value) ? (value as string[]) : typeof value === "string" ? [value] : [];
}

function addClass(node: Element, name: string) {
  node.properties.className = [...classes(node), name];
}

function textOf(node: Node): string {
  if (node.type === "text") return (node as Text).value;
  return ((node as Element).children ?? []).map(textOf).join("");
}

/**
 * A heading's text as the Markdown wrote it, which is what section ids come
 * from. KaTeX has already rendered the mathematics by the time this plugin
 * runs, and its rendered text repeats each formula three ways, so a formula
 * contributes the TeX source KaTeX keeps in its annotation instead.
 */
function sourceText(node: Node): string {
  if (node.type === "text") return (node as Text).value;
  if (isElement(node) && classes(node).includes("katex")) {
    const annotation = findAnnotation(node);
    return annotation ? textOf(annotation) : textOf(node);
  }
  return ((node as Element).children ?? []).map(sourceText).join("");
}

function findAnnotation(node: Node): Element | null {
  if (isElement(node, "annotation")) return node;
  for (const child of (node as Element).children ?? []) {
    const found = findAnnotation(child);
    if (found) return found;
  }
  return null;
}

function isBlank(node: Node): boolean {
  return node.type === "text" && !(node as Text).value.trim();
}

/** Blockquote → callout, when its first text starts with a `[!TYPE]` marker. */
function callout(node: Element): Element | null {
  const first = node.children.find((c) => !isBlank(c));
  if (!isElement(first, "p")) return null;
  const lead = first.children[0];
  if (!lead || lead.type !== "text") return null;
  const match = /^\s*\[!(\w+)\]\s*/.exec((lead as Text).value);
  if (!match) return null;
  const kind = match[1].toUpperCase();
  const label = CALLOUT_LABEL[kind];
  if (!label) return null;

  (lead as Text).value = (lead as Text).value.slice(match[0].length);
  const opening = kind === "QUESTION" ? splitQuestion(node, first) : first;
  const body = node.children.filter(
    (c) => !(c === opening && !textOf(opening).trim() && opening.children.length <= 1),
  );
  return el("aside", { className: ["callout", `callout-${kind.toLowerCase()}`], role: "note" }, [
    el("div", { className: ["callout-label"] }, [{ type: "text", value: label }]),
    el("div", { className: ["callout-body"] }, body),
  ]);
}

/**
 * Splits a question callout's first paragraph at its first line break, so
 * `> [!QUESTION] Why n − 1?` followed by `> Because…` gives the question a
 * paragraph of its own, set in bold, and the answer the next one.
 */
function splitQuestion(node: Element, first: Element): Element {
  const question: Node[] = [];
  const rest: Node[] = [];
  let split = false;
  for (const child of first.children) {
    if (split) {
      rest.push(child);
      continue;
    }
    const value = child.type === "text" ? (child as Text).value : null;
    const at = value?.indexOf("\n") ?? -1;
    if (value !== null && at >= 0) {
      question.push({ type: "text", value: value.slice(0, at) });
      rest.push({ type: "text", value: value.slice(at + 1) });
      split = true;
    } else if (isElement(child, "br")) {
      split = true;
    } else {
      question.push(child);
    }
  }
  const index = node.children.indexOf(first);
  const ask = el("p", { className: ["callout-question-text"] }, question);
  const parts: Node[] = [ask];
  if (rest.some((child) => textOf(child).trim() || isElement(child))) parts.push(el("p", {}, rest));
  node.children.splice(index, 1, ...parts);
  return ask;
}

/** Walks inline content, marking terms and run-in headings. */
function decorate(node: Element, ctx: { seenTerms: Set<string> }) {
  node.children.forEach((child, index) => {
    if (!isElement(child)) return;
    if (child.tagName === "strong") {
      const text = textOf(child).trim();
      const firstContent = node.children.findIndex((c) => !isBlank(c)) === index;
      if (firstContent && /[.:]$/.test(text) && (node.tagName === "p" || node.tagName === "li")) {
        addClass(child, "runin");
      } else if (isTerm(text) && !child.children.some((c) => isElement(c, "code"))) {
        addClass(child, "term");
        const key = text.toLowerCase();
        if (!ctx.seenTerms.has(key)) {
          ctx.seenTerms.add(key);
          child.properties.id = termId(text);
        }
      }
    }
    if (!classes(child).some((c) => c.startsWith("katex"))) decorate(child, ctx);
  });
}

/** Boxes each `### Worked example` with the blocks that follow it. */
function boxWorkedExamples(children: Node[]): Node[] {
  const out: Node[] = [];
  let box: Element | null = null;
  for (const child of children) {
    if (isElement(child) && /^h[1-3]$/.test(child.tagName)) {
      box = null;
      if (child.tagName === "h3" && /worked example|by hand/i.test(textOf(child))) {
        box = el("div", { className: ["worked"] }, [
          el("div", { className: ["worked-label"] }, [{ type: "text", value: "Worked example" }]),
          child,
        ]);
        out.push(box);
        continue;
      }
    }
    // A callout sums up the section, so it closes the example before it.
    if (isElement(child, "aside") && classes(child).includes("callout")) box = null;
    if (box) box.children.push(child);
    else out.push(child);
  }
  return out;
}

/** Frames display maths. */
function frameFormulas(children: Node[]): Node[] {
  return children.map((child) =>
    isElement(child, "span") && classes(child).includes("katex-display")
      ? el("div", { className: ["formula"] }, [child])
      : child,
  );
}

export default function rehypeChapter(options: RehypeChapterOptions = {}) {
  const deep = !!options.deep;
  const prefix = deep ? DEEP_PREFIX : CORE_PREFIX;
  const ctx = { seenTerms: new Set<string>() };
  return (tree: Root) => {
    ctx.seenTerms.clear();

    // Callouts first, so what they hold is decorated like any other text.
    tree.children = tree.children.map((child) =>
      isElement(child, "blockquote") ? callout(child) ?? child : child,
    );
    for (const child of tree.children) if (isElement(child)) decorate(child, ctx);

    const out: Node[] = [];
    let intro: Element | null = null;
    let current: Element | null = null;
    let number = 0;
    for (const child of tree.children) {
      // The reader shows the title itself, above the tier body.
      if (isElement(child, "h1")) {
        intro = el("div", { className: ["lesson-intro"] }, []);
        out.push(intro);
        continue;
      }
      if (isElement(child, "h2")) {
        const title = sourceText(child).trim();
        const kind = sectionKind(title);
        number += 1;
        child.children = [
          el("span", { className: ["h2-kicker"], ariaHidden: "true" }, [
            el("span", { className: ["h2-num"] }, [
              { type: "text", value: deep ? `D${number}` : String(number) },
            ]),
            el("span", { className: ["h2-kind"] }, [{ type: "text", value: KIND_LABEL[kind] }]),
          ]),
          el("span", { className: ["h2-text"] }, child.children),
        ];
        current = el(
          "section",
          {
            className: ["lesson-section"],
            id: sectionId(title, prefix),
            dataKind: kind,
            dataSection: "",
            ...(deep ? { dataDeep: "" } : {}),
          },
          [child],
        );
        out.push(current);
        continue;
      }
      if (current) current.children.push(child);
      else if (isBlank(child)) out.push(child);
      else {
        // Whatever comes before the first section is the tier's introduction.
        if (!intro) {
          intro = el("div", { className: ["lesson-intro"] }, []);
          out.push(intro);
        }
        intro.children.push(child);
      }
    }

    for (const node of out) {
      if (isElement(node, "section") || (isElement(node) && classes(node).includes("lesson-intro"))) {
        node.children = frameFormulas(boxWorkedExamples(node.children));
        for (const child of node.children) {
          if (isElement(child, "div") && classes(child).includes("worked")) {
            child.children = frameFormulas(child.children);
          }
        }
      }
    }

    // Each run-in heading in a pitfalls section becomes its own card,
    // whether the lesson writes them as paragraphs or as a list.
    const opensWithRunin = (node: Element) => {
      const first = node.children.find((c) => !isBlank(c));
      return isElement(first, "strong") && classes(first).includes("runin");
    };
    for (const node of out) {
      if (!isElement(node, "section") || node.properties.dataKind !== "pitfalls") continue;
      for (const child of node.children) {
        if (isElement(child, "p") && opensWithRunin(child)) addClass(child, "pitfall");
        if (isElement(child, "ul") || isElement(child, "ol")) {
          const items = child.children.filter((c): c is Element => isElement(c, "li"));
          if (items.length && items.every(opensWithRunin)) {
            addClass(child, "pitfall-list");
            items.forEach((item) => addClass(item, "pitfall"));
          }
        }
      }
    }

    tree.children = out;
  };
}
