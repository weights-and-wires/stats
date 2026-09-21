import { Suspense, memo, type ReactNode } from "react";
import ReactMarkdown, { type Components } from "react-markdown";
import rehypeKatex from "rehype-katex";
import remarkGfm from "remark-gfm";
import remarkMath from "remark-math";

import { getDemo } from "../demos";
import { rehypeHighlightCode } from "../lib/highlight";

const REMARK = [remarkGfm, remarkMath];
const REHYPE = [
  [rehypeKatex, { throwOnError: false, strict: false }],
  rehypeHighlightCode,
] as never;

/** The id a heading gets, so the contents rail can link to it. */
export function headingId(text: string): string {
  return text
    .toLowerCase()
    .replace(/[^a-z0-9\s-]/g, "")
    .trim()
    .replace(/\s+/g, "-");
}

/** Every `##` heading in a Markdown body, in order, for the contents rail. */
export function outline(markdown: string): { id: string; text: string }[] {
  const out: { id: string; text: string }[] = [];
  let fenced = false;
  for (const line of markdown.split("\n")) {
    if (line.startsWith("```")) {
      fenced = !fenced;
      continue;
    }
    if (fenced) continue;
    const match = /^##\s+(.+?)\s*$/.exec(line);
    if (match) out.push({ id: headingId(match[1]), text: match[1] });
  }
  return out;
}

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
        <div className="my-7 h-64 animate-pulse rounded-xl border border-ink-800 bg-ink-900/70" />
      }
    >
      <Component caption={parsed.caption} />
    </Suspense>
  );
}

function MissingDemo({ reason }: { reason: string }) {
  return (
    <div className="my-7 rounded-xl border border-bad-500/30 bg-bad-500/5 px-4 py-3 text-[13px] text-ink-400">
      {reason}
    </div>
  );
}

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

const components: Components = {
  pre({ node, children, ...props }) {
    const first = node?.children?.[0] as
      | { type?: string; tagName?: string; properties?: Record<string, unknown> }
      | undefined;
    if (first?.type === "element" && first.tagName === "code") {
      const names = first.properties?.className;
      const list = Array.isArray(names) ? names.map(String) : [String(names ?? "")];
      if (list.includes("language-demo")) {
        return <DemoBlock source={nodeText(first)} />;
      }
    }
    return <pre {...props}>{children}</pre>;
  },
  h2({ children, ...props }) {
    return (
      <h2 id={headingId(flatten(children))} {...props}>
        {children}
      </h2>
    );
  },
  a({ children, href, ...props }) {
    const external = typeof href === "string" && /^https?:/.test(href);
    return (
      <a
        href={href}
        {...props}
        {...(external ? { target: "_blank", rel: "noreferrer noopener" } : {})}
      >
        {children}
      </a>
    );
  },
};

function flatten(children: ReactNode): string {
  if (typeof children === "string") return children;
  if (typeof children === "number") return String(children);
  if (Array.isArray(children)) return children.map(flatten).join("");
  if (children && typeof children === "object" && "props" in children) {
    const withProps = children as { props?: { children?: ReactNode } };
    return flatten(withProps.props?.children);
  }
  return "";
}

/**
 * A chapter body: GitHub-flavoured Markdown, KaTeX for the mathematics,
 * highlight.js for the code, and the demo registry for the fenced demo blocks.
 *
 * Memoised because a body runs to a few thousand words and the chrome around
 * it rerenders whenever the reader moves a slider inside a demo.
 */
function Markdown({
  children,
  variant = "chapter",
}: {
  children: string;
  variant?: "chapter" | "opening" | "inline";
}) {
  const inline = variant === "inline";
  const Wrapper = inline ? "span" : "div";
  return (
    <Wrapper
      className={
        inline ? "prose-inline" : variant === "opening" ? "prose-opening" : "prose-chapter"
      }
    >
      <ReactMarkdown
        remarkPlugins={REMARK}
        rehypePlugins={REHYPE}
        components={inline ? inlineComponents : components}
      >
        {children}
      </ReactMarkdown>
    </Wrapper>
  );
}

export default memo(Markdown);
