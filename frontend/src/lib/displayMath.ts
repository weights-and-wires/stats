/**
 * Rewrites display maths into the fenced form remark-math reads as a block.
 *
 * remark-math only treats `$$` as a display block when each fence sits on a
 * line of its own. The chapters write display maths two other ways:
 *
 * - `$$...$$` on one line, which parses as inline maths and renders at text
 *   size in an otherwise empty paragraph; and
 * - `$$` followed by the first line of the equation, closed by `$$` at the end
 *   of a later line. remark-math reads the text after the opening fence as
 *   the block's meta, never finds a closing fence, and swallows the rest of
 *   the chapter into one equation that KaTeX cannot parse.
 *
 * Both become an opening `$$` line, the equation, and a closing `$$` line.
 * Code fences are left alone, and so is anything that does not close before
 * a blank line.
 */
export function fenceDisplayMath(markdown: string): string {
  const lines = markdown.split("\n");
  const out: string[] = [];
  let fenced = false;

  for (let i = 0; i < lines.length; i += 1) {
    const line = lines[i];
    if (/^\s*(```|~~~)/.test(line)) fenced = !fenced;
    const trimmed = line.trim();
    if (fenced || !trimmed.startsWith("$$") || trimmed === "$$") {
      out.push(line);
      continue;
    }

    // Find the line that closes the block, stopping at a blank line.
    let end = -1;
    for (let j = i; j < lines.length && (j === i || lines[j].trim() !== ""); j += 1) {
      const text = j === i ? trimmed.slice(2) : lines[j].trim();
      if (text.endsWith("$$")) {
        end = j;
        break;
      }
    }
    if (end === -1) {
      out.push(line);
      continue;
    }

    const indent = /^\s*/.exec(line)?.[0] ?? "";
    const body = lines.slice(i, end + 1).map((text) => text.trim());
    body[0] = body[0].slice(2);
    body[body.length - 1] = body[body.length - 1].slice(0, -2);
    out.push(`${indent}$$`);
    for (const text of body) if (text.trim()) out.push(`${indent}${text}`);
    out.push(`${indent}$$`);
    i = end;
  }
  return out.join("\n");
}
