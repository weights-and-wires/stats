/**
 * The PDF book: every chapter on one long page, laid out for print.
 *
 * scripts/build-book.mjs opens this page in headless Chrome, waits for
 * `window.__book.ready`, prints it once to find out where everything landed,
 * fills the page numbers in with `window.__setPages`, and prints it again.
 * The chapter bodies go through the same Markdown component the site uses, so
 * the book and the site cannot drift apart, and the demos render as still
 * figures.
 *
 * An edition is either one tier, which reads as a whole book at that level, or
 * the complete edition, which gives each chapter's levels in order. A one-tier
 * edition holds only the chapters written at that tier, so a topic dedicated
 * to other levels is left out of it, and its chapter numbers count the
 * chapters it holds.
 */

import { useEffect, useLayoutEffect, useRef, type ReactNode } from "react";

import Markdown from "../components/Markdown";
import Mark from "../components/Mark";
import { PrintedFigure } from "../demos/kit";
import { TIERS, type Problem, type Question, type Tier, type TierBody, type TierInfo } from "../lib/api";
import { sections, sectionId } from "../lib/outline";
import { splitPart } from "../lib/parts";

export const SITE = "stats.dotslasha.me";

export type Edition = "complete" | Tier;

export type BookChapter = {
  slug: string;
  title: string;
  part: string;
  question: string;
  summary: string;
  builds_on: string;
  leads_to: string;
  opening: string;
  tiers: Partial<Record<Tier, TierBody>>;
  /** The levels the chapter is written at. Most chapters have all four. */
  levels?: Tier[];
  /** True for a topic written at fewer than all four levels. */
  dedicated?: boolean;
};

/** Whether a chapter is written at a level, from `levels`, or from the texts it has. */
function hasLevel(chapter: BookChapter, tier: Tier): boolean {
  return (chapter.levels ?? (Object.keys(chapter.tiers) as Tier[])).includes(tier) && !!chapter.tiers[tier];
}

export type BookData = { commit: string; tiers: TierInfo[]; chapters: BookChapter[] };

/** One bookmark in the PDF's outline. `id` is the anchor it points at. */
export type OutlineEntry = { id: string; title: string; children: OutlineEntry[] };

export type BookReport = {
  error?: string;
  ready?: boolean;
  title?: string;
  subject?: string;
  outline?: OutlineEntry[];
  katexErrors?: string[];
  overflow?: string[];
  figures?: number;
};

declare global {
  interface Window {
    __book?: BookReport;
    __setPages?: (pages: Record<string, number>) => void;
  }
}

const chapterId = (slug: string) => `ch-${slug}`;
const levelId = (slug: string, tier: Tier) => `ch-${slug}--${tier}`;
const pageName = (slug: string, tier: Tier) => `lv-${slug}-${tier}`;

function editionName(edition: Edition, label: (tier: Tier) => string): string {
  return edition === "complete" ? "Complete edition" : `${label(edition)} edition`;
}

/** A CSS string literal, for the running heads. */
function cssString(text: string): string {
  return `"${text.replace(/\\/g, "\\\\").replace(/"/g, '\\"').replace(/\n/g, " ")}"`;
}

/** Chapters grouped into parts, in the order the parts first appear. */
function groupParts(chapters: BookChapter[]) {
  const parts: { part: string; number: string; name: string; chapters: { chapter: BookChapter; n: number }[] }[] = [];
  chapters.forEach((chapter, index) => {
    let last = parts[parts.length - 1];
    if (!last || last.part !== chapter.part) {
      const { number, name } = splitPart(chapter.part);
      last = { part: chapter.part, number: number || String(parts.length + 1), name, chapters: [] };
      parts.push(last);
    }
    last.chapters.push({ chapter, n: index + 1 });
  });
  return parts;
}

/** Waits for the lazy demos, the fonts, and the layout to settle. */
async function settled(): Promise<void> {
  const deadline = Date.now() + 90_000;
  let quiet = 0;
  while (Date.now() < deadline && quiet < 5) {
    await new Promise((resolve) => window.setTimeout(resolve, 100));
    quiet = document.querySelector('[aria-busy="true"]') ? 0 : quiet + 1;
  }
  await document.fonts.ready;
  await new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve)));
}

/**
 * Print has no horizontal scroll, so anything wider than the text block is
 * shrunk until it fits, and whatever still does not fit is reported.
 */
function fitToMeasure(): string[] {
  const overflow: string[] = [];
  // `box` takes the smaller type, `inner` is what has to fit, and `width` is
  // the room it has.
  const shrink = (box: HTMLElement, inner: HTMLElement, width: number, what: string, floor: number) => {
    let scale = 1;
    for (let step = 0; step < 8 && inner.scrollWidth > width + 1 && scale > floor; step += 1) {
      scale = Math.max(floor, scale * Math.min(0.97, width / inner.scrollWidth));
      box.style.fontSize = `${scale}em`;
    }
    if (inner.scrollWidth > width + 1) {
      const where = box.closest("[data-where]")?.getAttribute("data-where") ?? "?";
      overflow.push(`${where}: ${what}: ${(box.textContent ?? "").slice(0, 70)}`);
    }
  };
  document.querySelectorAll<HTMLElement>(".katex-display").forEach((display) => {
    const katex = display.querySelector<HTMLElement>(".katex");
    if (katex) shrink(display, katex, display.clientWidth, "display maths", 0.55);
  });
  document.querySelectorAll<HTMLElement>(".lesson table").forEach((table) => {
    const room = table.parentElement?.clientWidth ?? table.clientWidth;
    shrink(table, table, room, "table", 0.7);
  });
  document.querySelectorAll<HTMLElement>(".lesson pre").forEach((pre) => {
    shrink(pre, pre, pre.clientWidth, "code", 0.8);
  });
  return overflow;
}

export default function Book({ data, edition }: { data: BookData; edition: Edition }) {
  const label = (tier: Tier) => data.tiers.find((entry) => entry.tier === tier)?.label ?? tier;
  const tiers: Tier[] = edition === "complete" ? [...TIERS] : [edition];
  const complete = edition === "complete";
  // The complete edition prints every chapter. A one-level edition prints the
  // chapters written at its level.
  const chapters = complete ? data.chapters : data.chapters.filter((chapter) => hasLevel(chapter, edition));
  const parts = groupParts(chapters);
  const title = `Statistics — ${editionName(edition, label)}`;
  const tierCount = chapters.length;
  const dedicated = chapters.some((chapter) => chapter.dedicated);

  useEffect(() => {
    document.title = title;
    document.documentElement.dataset.tier = complete ? "undergrad" : edition;

    window.__setPages = (pages) => {
      document.querySelectorAll<HTMLElement>("[data-pg]").forEach((node) => {
        const page = pages[node.dataset.pg ?? ""];
        node.textContent = page ? String(page) : "";
      });
    };

    const outline: OutlineEntry[] = [
      { id: "contents", title: "Contents", children: [] },
      { id: "about", title: "How this book works", children: [] },
      ...parts.map((part) => ({
        id: `part-${part.number}`,
        title: `Part ${part.number}. ${part.name}`,
        children: part.chapters.map(({ chapter, n }) => {
          const levels = tiers
            .filter((tier) => chapter.tiers[tier])
            .map((tier) => ({
              tier,
              children: sections(chapter.tiers[tier]!.body).map((section, i) => ({
                id: `${levelId(chapter.slug, tier)}--${section.id}`,
                title: `§${i + 1} ${plain(section.title)}`,
                children: [],
              })),
            }));
          return {
            id: chapterId(chapter.slug),
            title: `${n}. ${chapter.title}`,
            children: complete
              ? levels.map((level) => ({
                  id: levelId(chapter.slug, level.tier),
                  title: label(level.tier),
                  children: level.children,
                }))
              : (levels[0]?.children ?? []),
          };
        }),
      })),
    ];

    let live = true;
    settled().then(() => {
      if (!live) return;
      const overflow = fitToMeasure();
      window.__book = {
        ready: true,
        title,
        subject: complete
          ? "Statistics from class 12 to the research frontier, every chapter at every level it is written at."
          : `Statistics from a table of numbers to the research frontier, at the ${label(edition).toLowerCase()} level.`,
        outline,
        katexErrors: Array.from(document.querySelectorAll<HTMLElement>(".katex-error")).map(
          (node) => `${node.closest("[data-where]")?.getAttribute("data-where") ?? "?"}: ${node.title || node.textContent}`,
        ),
        overflow,
        figures: document.querySelectorAll("figure.demo").length,
      };
    });
    return () => {
      live = false;
    };
    // The book renders once per page load.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // The running heads: the edition on the left-hand page, the chapter (and in
  // the complete edition, the level) on the right. Each level is its own named
  // page so its right-hand head can say which chapter it belongs to.
  const pageRules = chapters
    .flatMap((chapter, index) =>
      tiers
        .filter((tier) => chapter.tiers[tier])
        .map((tier) => {
          const name = pageName(chapter.slug, tier);
          const head = complete
            ? `${index + 1} · ${chapter.title} · ${label(tier)}`
            : `${index + 1} · ${chapter.title}`;
          return `.${name}{page:${name}}@page ${name}:right{@top-right{content:${cssString(head)}}}`;
        }),
    )
    .join("\n");
  // Chrome lets a later :left rule beat an earlier named page, whatever the
  // specificity, so the pages without a running head say so again here, one
  // rule each, because Chrome ignores a list of page names.
  const editionHead = [
    `@page :left{@top-left{content:${cssString(`Statistics · ${editionName(edition, label)}`)}}}`,
    ...["cover", "front", "part", "opener"].map((name) => `@page ${name}{@top-left{content:none}@top-right{content:none}}`),
  ].join("\n");

  return (
    <div className={`book ${complete ? "book-complete" : "book-tier"}`}>
      <style>{`${editionHead}\n${pageRules}`}</style>

      <Cover edition={edition} label={label} tierInfo={data.tiers} chapters={tierCount} dedicated={dedicated} />
      <Contents parts={parts} tiers={tiers} label={label} complete={complete} />
      <About edition={edition} label={label} tierInfo={data.tiers} chapters={tierCount} dedicated={dedicated} />

      {parts.map((part) => (
        <div key={part.part}>
          <section id={`part-${part.number}`} className="part-page">
            <p className="part-kicker">Part {part.number}</p>
            <h1 className="part-title">{part.name}</h1>
            <ol className="part-chapters">
              {part.chapters.map(({ chapter, n }) => (
                <li key={chapter.slug}>
                  <span className="part-chapter-n">{n}</span>
                  <span>
                    <span className="part-chapter-title">{chapter.title}</span>
                    {chapter.question && <span className="part-chapter-q">{chapter.question}</span>}
                  </span>
                </li>
              ))}
            </ol>
          </section>

          {part.chapters.map(({ chapter, n }) => (
            <Chapter
              key={chapter.slug}
              chapter={chapter}
              n={n}
              tiers={tiers}
              label={label}
              complete={complete}
              next={chapters[n]}
            />
          ))}
        </div>
      ))}
    </div>
  );
}

/** Heading text without its Markdown: backticks, emphasis, and dollar signs. */
function plain(text: string): string {
  return text.replace(/[`*_]/g, "").replace(/\$([^$]*)\$/g, "$1");
}

function Cover({
  edition,
  label,
  tierInfo,
  chapters,
  dedicated,
}: {
  edition: Edition;
  label: (tier: Tier) => string;
  tierInfo: TierInfo[];
  chapters: number;
  /** Whether any chapter is a topic written for some levels only. */
  dedicated: boolean;
}) {
  const built = new Date().toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" });
  const blurb =
    edition === "complete"
      ? `Every chapter at every level it is written at, from class 12 to the research frontier.`
      : tierInfo.find((entry) => entry.tier === edition)?.blurb;
  const kicker =
    edition !== "complete"
      ? `${chapters} chapters at the ${label(edition).toLowerCase()} level`
      : dedicated
        ? `${chapters} chapters, most written four times`
        : `${chapters} chapters, each written four times`;
  return (
    <section className="cover">
      <div className="cover-top">
        <Mark size={44} />
        <span className="cover-site">{SITE}</span>
      </div>
      <div className="cover-main">
        <p className="cover-kicker">{kicker}</p>
        <h1 className="cover-title">Statistics</h1>
        <p className="cover-subtitle">From a table of numbers to the research frontier</p>
        <div className="cover-edition" data-tier={edition === "complete" ? undefined : edition}>
          <p className="cover-edition-name">
            {edition !== "complete" && <span className="dot" aria-hidden />}
            {editionName(edition, label)}
          </p>
          {blurb && <p className="cover-edition-blurb">{blurb}</p>}
        </div>
      </div>
      <div className="cover-foot">
        <div className="cover-levels" aria-hidden>
          {TIERS.map((tier) => (
            <span key={tier} data-tier={tier} className={edition === "complete" || edition === tier ? "" : "is-dim"}>
              <span className="dot" />
              {label(tier)}
            </span>
          ))}
        </div>
        <p className="cover-built">Built {built}</p>
      </div>
    </section>
  );
}

function Contents({
  parts,
  tiers,
  label,
  complete,
}: {
  parts: ReturnType<typeof groupParts>;
  tiers: Tier[];
  label: (tier: Tier) => string;
  complete: boolean;
}) {
  return (
    <nav id="contents" className="front toc" aria-label="Contents">
      <h1 className="front-title">Contents</h1>
      <a href="#about" className="toc-row toc-front">
        <span className="toc-title">How this book works</span>
        <span className="toc-leader" />
        <span className="pg" data-pg="about" />
      </a>
      {parts.map((part) => (
        <div key={part.part} className="toc-part">
          <a href={`#part-${part.number}`} className="toc-part-title">
            <span className="toc-part-n">Part {part.number}</span>
            <span className="toc-title">{part.name}</span>
            <span className="toc-leader" />
            <span className="pg" data-pg={`part-${part.number}`} />
          </a>
          {part.chapters.map(({ chapter, n }) => (
            <div key={chapter.slug} className="toc-chapter">
              <a href={`#${chapterId(chapter.slug)}`} className="toc-row">
                <span className="toc-n">{n}</span>
                <span className="toc-title">{chapter.title}</span>
                <span className="toc-leader" />
                <span className="pg" data-pg={chapterId(chapter.slug)} />
              </a>
              {complete && (
                <p className="toc-levels">
                  {tiers
                    .filter((tier) => chapter.tiers[tier])
                    .map((tier) => (
                      <a key={tier} href={`#${levelId(chapter.slug, tier)}`} data-tier={tier}>
                        <span className="dot" aria-hidden />
                        {label(tier)} <span className="pg" data-pg={levelId(chapter.slug, tier)} />
                      </a>
                    ))}
                </p>
              )}
            </div>
          ))}
        </div>
      ))}
    </nav>
  );
}

function About({
  edition,
  label,
  tierInfo,
  chapters,
  dedicated,
}: {
  edition: Edition;
  label: (tier: Tier) => string;
  tierInfo: TierInfo[];
  /** How many chapters this edition prints. */
  chapters: number;
  /** Whether any chapter is a topic written for some levels only. */
  dedicated: boolean;
}) {
  return (
    <section id="about" className="front about">
      <h1 className="front-title">How this book works</h1>
      <div className="lesson">
        <p>
          {chapters} chapters run from a table of numbers to the research frontier.{" "}
          {dedicated
            ? "Most chapters are written four times: for a school student, an undergraduate, a postgraduate, and someone choosing a research problem. Some topics are written only for the levels they belong to."
            : "Every chapter is written four times: for a school student, an undergraduate, a postgraduate, and someone choosing a research problem."}
        </p>
        <p>
          Read one level straight through and you have read a whole book at that level. Stay on one chapter and climb,
          and you meet the same idea again with the scaffolding the level below had to leave out. A lower level leaves
          conditions out; it never states a different result.
        </p>
        {edition === "complete" ? (
          <p>
            This is the complete edition. Each chapter opens once, with the question it answers and the question it
            inherits, and then gives its levels in order, each on a new page. The running head on a right-hand page
            names the chapter and the level you are in.
          </p>
        ) : (
          <p>
            This is the {label(edition).toLowerCase()} edition: every chapter written at the{" "}
            {label(edition).toLowerCase()} level, in order. The other three levels have editions of their own, and
            every level of every chapter is online at <a href={`https://${SITE}`}>{SITE}</a>.
          </p>
        )}
      </div>

      <dl className="about-levels">
        {tierInfo.map((info) => (
          <div key={info.tier} data-tier={info.tier} className={edition === "complete" || edition === info.tier ? "" : "is-dim"}>
            <dt>
              <span className="dot" aria-hidden />
              {info.label}
            </dt>
            <dd>{info.blurb}</dd>
          </div>
        ))}
      </dl>

      <div className="lesson about-notes">
        <p>
          <strong className="runin">Sections.</strong> Each level is split into numbered sections, and the kind of
          section sits beside its number: a warm-up, a worked example, the pitfalls, the next level up. Worked examples
          sit in shaded boxes, and each level lists its sections, with page numbers, where it starts.
        </p>
        <p>
          <strong className="runin">Check yourself.</strong> Each level ends with a few questions. The answers follow
          straight after, so cover them and answer each question in your head first.
        </p>
        <p>
          <strong className="runin">Classwork and homework.</strong> The school, undergraduate, and postgraduate
          levels then set problems to work on paper, and the research level sets none. Classwork is solved in full
          straight after each problem. Homework lists the problems first, and the answers and the working follow them.
        </p>
        <p>
          <strong className="runin">Figures.</strong> The site has interactive demos that you can push on. Here they
          are still figures, drawn from the same seeded simulations, and each one names the page where you can use it.
        </p>
      </div>
    </section>
  );
}

function Chapter({
  chapter,
  n,
  tiers,
  label,
  complete,
  next,
}: {
  chapter: BookChapter;
  n: number;
  tiers: Tier[];
  label: (tier: Tier) => string;
  complete: boolean;
  next?: BookChapter;
}) {
  const present = tiers.filter((tier) => chapter.tiers[tier]);
  const part = splitPart(chapter.part);
  return (
    <PrintedFigure.Provider value={{ url: `${SITE}/book/${chapter.slug}` }}>
      <article className="chapter">
        <header id={chapterId(chapter.slug)} className="opener">
          <p className="opener-kicker">
            <span className="opener-n">Chapter {n}</span>
            <span>{part.number ? `Part ${part.number}, ${part.name}` : part.name}</span>
          </p>
          <h1 className="opener-title">{chapter.title}</h1>
          {chapter.question && <p className="opener-question">{chapter.question}</p>}
          {chapter.builds_on && (
            <Thread label="Where you have come from">
              <p>{chapter.builds_on}</p>
            </Thread>
          )}
          {complete && present.length > 0 && (
            <div className="opener-levels">
              <p className="mini-toc-label">{present.length === 4 ? "The four levels" : "The levels"}</p>
              <ol className="mini-toc">
                {present.map((tier) => (
                  <li key={tier} data-tier={tier}>
                    <a href={`#${levelId(chapter.slug, tier)}`}>
                      <span className="dot" aria-hidden />
                      <span className="toc-title">{label(tier)}</span>
                      {chapter.tiers[tier]?.minutes ? (
                        <span className="mini-toc-kind">{chapter.tiers[tier]!.minutes} min</span>
                      ) : null}
                      <span className="toc-leader" />
                      <span className="pg" data-pg={levelId(chapter.slug, tier)} />
                    </a>
                  </li>
                ))}
              </ol>
            </div>
          )}
          {chapter.opening && (
            <div className="opener-body" data-where={`${chapter.slug} opening`}>
              <Markdown variant="opening">{chapter.opening}</Markdown>
            </div>
          )}
        </header>

        {present.map((tier, index) => (
          <Level key={tier} slug={chapter.slug} tier={tier} body={chapter.tiers[tier]!} label={label(tier)}>
            {/* Inside the last level, because leaving its named page would
                start a new one for this box alone. */}
            {index === present.length - 1 && chapter.leads_to && (
              <Thread label="Where this goes next" end>
                <p>{chapter.leads_to}</p>
                {next && (
                  <p className="thread-next">
                    Continues in{" "}
                    <a href={`#${chapterId(next.slug)}`}>
                      chapter {n + 1}, {next.title}
                    </a>
                    .
                  </p>
                )}
              </Thread>
            )}
          </Level>
        ))}
      </article>
    </PrintedFigure.Provider>
  );
}

function Thread({ label, end = false, children }: { label: string; end?: boolean; children: ReactNode }) {
  return (
    <aside className={`thread ${end ? "thread-end" : ""}`}>
      <p className="thread-label">{label}</p>
      {children}
    </aside>
  );
}

/** The class 12 textbook is filed as `12.pdf`, which means nothing on paper. */
function source(text: string): string {
  return text.replace(/^12\.pdf\b/, "Class 12 textbook");
}

const KIND_SHORT: Record<string, string> = {
  recap: "Warm-up",
  example: "Worked example",
  pitfalls: "Pitfalls",
  reference: "Reference",
  stepup: "Next level",
  settled: "Known results",
  open: "Open problems",
  practice: "In practice",
  reading: "Reading list",
};

function Level({
  slug,
  tier,
  body,
  label,
  children,
}: {
  slug: string;
  tier: Tier;
  body: TierBody;
  label: string;
  children?: ReactNode;
}) {
  const id = levelId(slug, tier);
  const bodyRef = useRef<HTMLDivElement>(null);
  const outline = sections(body.body);

  // Every chapter uses the same section headings, so the ids rehypeChapter
  // gives them repeat from chapter to chapter. Prefix them with the level so
  // the links in the level's own contents land in the right place.
  useLayoutEffect(() => {
    bodyRef.current?.querySelectorAll<HTMLElement>("[id]").forEach((node) => {
      if (!node.id.startsWith(`${id}--`)) node.id = `${id}--${node.id}`;
    });
  }, [id]);

  return (
    <section id={id} className={`level ${pageName(slug, tier)}`} data-tier={tier}>
      <header className="level-head">
        <p className="level-kicker">
          <span className="dot" aria-hidden />
          <span className="level-name">{label} level</span>
          {body.minutes ? <span className="level-minutes">{body.minutes} min</span> : null}
        </p>
        {body.sources.length > 0 && <p className="level-sources">Follows {body.sources.map(source).join(" · ")}</p>}
        {outline.length > 0 && (
          <ol className="mini-toc">
            {outline.map((section, index) => (
              <li key={section.id}>
                <a href={`#${id}--${sectionId(section.title)}`}>
                  <span className="mini-toc-n">§{index + 1}</span>
                  <span className="toc-title">
                    <Markdown variant="inline">{section.title}</Markdown>
                  </span>
                  {KIND_SHORT[section.kind] &&
                    !section.title.toLowerCase().includes(KIND_SHORT[section.kind].toLowerCase()) && (
                      <span className="mini-toc-kind">{KIND_SHORT[section.kind]}</span>
                    )}
                  <span className="toc-leader" />
                  <span className="pg" data-pg={`${id}--${section.id}`} />
                </a>
              </li>
            ))}
          </ol>
        )}
      </header>

      <div ref={bodyRef} className="level-body" data-where={`${slug} ${tier}`}>
        <Markdown>{body.body}</Markdown>
      </div>

      <CheckYourself questions={body.questions} where={`${slug} ${tier} questions`} />
      <Classwork problems={body.problems.classwork} where={`${slug} ${tier} classwork`} />
      <Homework problems={body.problems.homework} where={`${slug} ${tier} homework`} />
      {children}
    </section>
  );
}

function CheckYourself({ questions, where }: { questions: Question[]; where: string }) {
  if (questions.length === 0) return null;
  return (
    <section className="check" data-where={where}>
      <h3 className="check-title">Check yourself</h3>
      <ol className="check-list">
        {questions.map((question, index) => (
          <li key={index}>
            <Markdown variant="plain">{question.q}</Markdown>
          </li>
        ))}
      </ol>
      <h4 className="check-answers-title">Answers</h4>
      <ol className="check-list check-answers">
        {questions.map((question, index) => (
          <li key={index}>
            <Markdown variant="plain">{question.a}</Markdown>
          </li>
        ))}
      </ol>
    </section>
  );
}

const LETTERS = "ABCDE";

function ProblemText({ problem }: { problem: Problem }) {
  return (
    <>
      <p className="problem-title">
        <Markdown variant="inline">{problem.title}</Markdown>
      </p>
      <Markdown variant="plain">{problem.problem}</Markdown>
      {problem.choices.length > 0 && (
        <ol className="problem-choices">
          {problem.choices.map((choice, index) => (
            <li key={index}>
              <span className="problem-letter">{LETTERS[index]}.</span>
              <Markdown variant="inline">{choice}</Markdown>
            </li>
          ))}
        </ol>
      )}
    </>
  );
}

function Working({ problem }: { problem: Problem }) {
  return (
    <div className="problem-working">
      <p className="problem-label">Answer</p>
      <Markdown variant="plain">{problem.answer ?? ""}</Markdown>
      <p className="problem-label">Solution</p>
      <Markdown variant="plain">{problem.solution ?? ""}</Markdown>
    </div>
  );
}

/** Classwork prints each solution straight after its problem. */
function Classwork({ problems, where }: { problems: Problem[]; where: string }) {
  if (problems.length === 0) return null;
  return (
    <section className="check problems" data-where={where}>
      <h3 className="check-title">Classwork</h3>
      <ol className="check-list problem-list">
        {problems.map((problem, index) => (
          <li key={index}>
            <ProblemText problem={problem} />
            <Working problem={problem} />
          </li>
        ))}
      </ol>
    </section>
  );
}

/** Homework prints every problem first, so the working can be covered. */
function Homework({ problems, where }: { problems: Problem[]; where: string }) {
  if (problems.length === 0) return null;
  return (
    <section className="check problems" data-where={where}>
      <h3 className="check-title">Homework</h3>
      <ol className="check-list problem-list">
        {problems.map((problem, index) => (
          <li key={index}>
            <ProblemText problem={problem} />
            {problem.hint && (
              <p className="problem-hint">
                <span className="problem-label">Hint.</span> <Markdown variant="inline">{problem.hint}</Markdown>
              </p>
            )}
          </li>
        ))}
      </ol>
      <h4 className="check-answers-title">Answers and solutions</h4>
      <ol className="check-list check-answers problem-list">
        {problems.map((problem, index) => (
          <li key={index}>
            <Working problem={problem} />
          </li>
        ))}
      </ol>
    </section>
  );
}
