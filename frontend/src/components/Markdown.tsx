import { Suspense, memo, useState, type ComponentProps, type ReactNode } from "react";
import ReactMarkdown, { type Components } from "react-markdown";
import rehypeKatex from "rehype-katex";
import remarkGfm from "remark-gfm";
import remarkMath from "remark-math";

import { getDemo } from "../demos";
import MermaidBlock from "./MermaidBlock";
import { fenceDisplayMath } from "../lib/displayMath";
import { rehypeHighlightCode } from "../lib/highlight";
import rehypeChapter from "../lib/rehypeChapter";

const REMARK = [remarkGfm, remarkMath];
const KATEX = [rehypeKatex, { throwOnError: false, strict: false }];
const REHYPE_CHAPTER = [KATEX, rehypeHighlightCode, rehypeChapter] as never;
const REHYPE_DEEP = [KATEX, rehypeHighlightCode, [rehypeChapter, { deep: true }]] as never;
const REHYPE_CHAPTER_MARGIN = [KATEX, rehypeHighlightCode, [rehypeChapter, { margin: true }]] as never;
const REHYPE_DEEP_MARGIN = [KATEX, rehypeHighlightCode, [rehypeChapter, { deep: true, margin: true }]] as never;
const REHYPE_PLAIN = [KATEX, rehypeHighlightCode] as never;

/** The text inside a hast node, however deeply the highlighter nested it. */
function nodeText(node: unknown): string {
  if (!node || typeof node !== "object") return "";
  const candidate = node as { type?: string; value?: string; children?: unknown[] };
  if (candidate.type === "text") return candidate.value ?? "";
  if (Array.isArray(candidate.children)) return candidate.children.map(nodeText).join("");
  return "";
}

/**
 * One interactive demo, named by a fenced ```demo block.
 *
 * The block holds JSON with an `id` and a `caption`. An id the registry does
 * not know, or JSON that does not parse, renders as a visible note rather than
 * as nothing, because a silently missing figure is the kind of thing nobody
 * notices until a reader asks what the text is pointing at.
 */
function DemoBlock({ source }: { source: string }) {
  let parsed: { id?: string; caption?: string };
  try {
    parsed = JSON.parse(source) as { id?: string; caption?: string };
  } catch {
    return <MissingDemo reason="This demo block is not valid JSON." />;
  }

  const entry = parsed.id ? getDemo(parsed.id) : undefined;
  if (!entry) {
    return <MissingDemo reason={`There is no demo called "${parsed.id ?? ""}".`} />;
  }

  const { Component } = entry;
  return (
    <Suspense
      fallback={
        <div className="my-8 h-64 rounded-[10px] bg-chrome shadow-[inset_0_0_0_1px_var(--rule)]" aria-busy="true" />
      }
    >
      <Component caption={parsed.caption} />
    </Suspense>
  );
}

function MissingDemo({ reason }: { reason: string }) {
  return (
    <div className="callout callout-warning font-sans text-[13.5px]" role="note">
      {reason}
    </div>
  );
}

/** A code block with its language named and a copy button, a demo, or a Mermaid diagram. */
function Pre({ node, children, ...props }: ComponentProps<"pre"> & { node?: unknown }) {
  const first = (node as { children?: unknown[] } | undefined)?.children?.[0] as
    | { type?: string; tagName?: string; properties?: Record<string, unknown> }
    | undefined;
  if (first?.type === "element" && first.tagName === "code") {
    const names = first.properties?.className;
    const list = Array.isArray(names) ? names.map(String) : [String(names ?? "")];
    if (list.includes("language-demo")) return <DemoBlock source={nodeText(first)} />;
    if (list.includes("language-mermaid")) return <MermaidBlock source={nodeText(first).replace(/\n$/, "")} />;
  }
  return <CodeBlock {...props}>{children}</CodeBlock>;
}

function CodeBlock({ children, ...props }: ComponentProps<"pre">) {
  const [copied, setCopied] = useState(false);
  const code = findCode(children);
  const language = /language-(\w+)/.exec(code?.className ?? "")?.[1];

  function copy() {
    navigator.clipboard
      ?.writeText(code?.text ?? "")
      .then(() => {
        setCopied(true);
        window.setTimeout(() => setCopied(false), 1400);
      })
      .catch(() => undefined);
  }

  return (
    <div className="codeblock">
      <div className="codeblock-bar">
        <span>{language ?? "code"}</span>
        <button type="button" onClick={copy} aria-label="Copy the code">
          {copied ? "Copied" : "Copy"}
        </button>
      </div>
      <pre {...props}>{children}</pre>
    </div>
  );
}

function findCode(children: ReactNode): { className?: string; text: string } | null {
  const child = Array.isArray(children) ? children[0] : children;
  if (!child || typeof child !== "object" || !("props" in child)) return null;
  const props = child.props as { className?: string; children?: ReactNode };
  return { className: props.className, text: flatten(props.children) };
}

function flatten(node: ReactNode): string {
  if (node == null || typeof node === "boolean") return "";
  if (typeof node === "string" || typeof node === "number") return String(node);
  if (Array.isArray(node)) return node.map(flatten).join("");
  if (typeof node === "object" && "props" in node) {
    return flatten((node.props as { children?: ReactNode }).children);
  }
  return "";
}

function A({ node, children, href, ...props }: ComponentProps<"a"> & { node?: unknown }) {
  void node;
  const external = typeof href === "string" && /^https?:/.test(href);
  return (
    <a href={href} {...props} {...(external ? { target: "_blank", rel: "noreferrer noopener" } : {})}>
      {children}
    </a>
  );
}

const components: Components = { pre: Pre, a: A };

/**
 * The inline variant renders a paragraph as a span.
 *
 * A self-check question sits inside a `<button>`, whose content model is
 * phrasing content, so a `<p>` there is invalid HTML. The questions still carry
 * mathematics, so they have to go through the Markdown pipeline rather than
 * being printed as text.
 */
const inlineComponents: Components = {
  p({ children }) {
    return <span>{children}</span>;
  },
};

/**
 * Chapter Markdown: GitHub-flavoured Markdown, KaTeX for the mathematics
 * (with its display blocks fenced first, see lib/displayMath),
 * lowlight for the code, the demo registry for fenced demo blocks, Mermaid
 * for fenced mermaid blocks, and rehypeChapter for the sections, callouts,
 * and terms. Slides use the `chapter` variant, so their callouts render too.
 *
 * Memoised because a body runs to a few thousand words and the chrome around
 * it rerenders whenever the reader moves a slider inside a demo.
 *
 * - `margin` (reader only) turns footnotes into sidenotes and short tips into
 *   margin notes.
 * - `chapter` is a tier body, with its sections numbered and labelled.
 * - `deep` is a tier's "Going deeper" file, structured like `chapter` with
 *   section ids that start `d-`.
 * - `opening` is the shared opening, set a size up and left unstructured.
 * - `plain` is a short block, such as a self-check answer.
 * - `inline` is one sentence inside a button.
 */
function Markdown({
  children,
  variant = "chapter",
  margin = false,
}: {
  children: string;
  variant?: "chapter" | "deep" | "opening" | "plain" | "inline";
  /** The reader has a margin: footnotes become sidenotes, short tips margin notes. */
  margin?: boolean;
}) {
  if (variant === "inline") {
    return (
      <span className="lesson lesson-inline">
        <ReactMarkdown remarkPlugins={REMARK} rehypePlugins={REHYPE_PLAIN} components={inlineComponents}>
          {children}
        </ReactMarkdown>
      </span>
    );
  }
  const className =
    variant === "opening" ? "lesson lesson-opening" : variant === "plain" ? "lesson lesson-inline" : "lesson";
  return (
    <div className={className}>
      <ReactMarkdown
        remarkPlugins={REMARK}
        rehypePlugins={
          variant === "chapter"
            ? margin
              ? REHYPE_CHAPTER_MARGIN
              : REHYPE_CHAPTER
            : variant === "deep"
              ? margin
                ? REHYPE_DEEP_MARGIN
                : REHYPE_DEEP
              : REHYPE_PLAIN
        }
        components={components}
      >
        {fenceDisplayMath(children)}
      </ReactMarkdown>
    </div>
  );
}

export default memo(Markdown);
