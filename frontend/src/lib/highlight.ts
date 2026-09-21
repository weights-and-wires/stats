/**
 * Syntax highlighting for the two languages the chapters actually use.
 *
 * `rehype-highlight` imports lowlight's `common` grammar set at the top of its
 * module, so the whole set lands in the bundle whatever you pass as options.
 * The chapters carry Python and a little R, so registering those two against
 * lowlight directly costs about twenty lines and saves roughly half a megabyte
 * of grammars for languages that never appear.
 */

import python from "highlight.js/lib/languages/python";
import rLang from "highlight.js/lib/languages/r";
import { createLowlight } from "lowlight";
import type { Element, Root } from "hast";
import { visit } from "unist-util-visit";

const lowlight = createLowlight({ python, r: rLang });

/** The language named by a `language-x` class, if the node has one. */
function languageOf(node: Element): string | null {
  const names = node.properties?.className;
  const list = Array.isArray(names) ? names.map(String) : [];
  for (const name of list) {
    if (name.startsWith("language-")) return name.slice("language-".length);
  }
  return null;
}

/** Highlights `<pre><code class="language-…">` for the registered languages. */
export function rehypeHighlightCode() {
  return function transform(tree: Root) {
    visit(tree, "element", (node: Element, _index, parent) => {
      if (node.tagName !== "code") return;
      const parentElement = parent as Element | undefined;
      if (parentElement?.tagName !== "pre") return;

      const language = languageOf(node);
      // A `demo` block is data for the renderer, not code, and an
      // unregistered language stays plain rather than throwing.
      if (!language || language === "demo" || !lowlight.registered(language)) {
        return;
      }

      const source = node.children
        .map((child) => (child.type === "text" ? child.value : ""))
        .join("");

      const result = lowlight.highlight(language, source);
      node.children = result.children as Element["children"];
      const names = node.properties.className;
      node.properties.className = [
        ...(Array.isArray(names) ? names.map(String) : []),
        "hljs",
      ];
    });
  };
}
