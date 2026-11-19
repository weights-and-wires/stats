import { useMemo, type ReactNode } from "react";
import { Link, useNavigate } from "react-router-dom";

import Mark from "../../components/Mark";
import { minutes } from "../../components/LecturePlayer";
import { TIER_COLOUR, TIER_LABEL, TierDot } from "../../components/TierSwitch";
import { useLoad } from "../../components/teach/kit";
import { api, atLevel, TIERS, type LectureListing, type LectureSummary, type Part, type Tier, type TierInfo } from "../../lib/api";
import { levelNumbers, partsAtLevel, splitPart } from "../../lib/parts";
import type { ReadMap } from "../../lib/progress";

/** How many lectures the landing page features. */
const FEATURED = 6;

/**
 * The home page for a visitor who isn't signed in: what the book is, its four
 * levels and seven parts, a few of its lectures, and the two ways in, reading
 * or signing in.
 */
export default function Landing({
  parts,
  tier,
  onTier,
  tierInfo,
  read,
}: {
  parts: Part[];
  tier: Tier;
  onTier: (tier: Tier) => void;
  tierInfo: TierInfo[];
  read: ReadMap;
}) {
  const navigate = useNavigate();
  const lectures = useLoad(() => api.lectures(), []);
  const chapters = useMemo(() => parts.flatMap((part) => part.chapters), [parts]);
  // The parts and the next chapter follow the reader's level, which leaves
  // out the topics written only for other levels.
  const shelf = useMemo(() => partsAtLevel(parts, tier), [parts, tier]);
  const numbers = useMemo(() => levelNumbers(parts, tier), [parts, tier]);
  const atTier = chapters.filter((chapter) => atLevel(chapter, tier));
  const started = chapters.some((chapter) => read[chapter.slug]);
  const next = atTier.find((chapter) => !read[chapter.slug]) ?? atTier[0];
  const start = next ? `/book/${next.slug}` : "/book";
  const featured = useMemo(() => pickFeatured(lectures.data?.lectures ?? []), [lectures.data]);
  const lectureCount = lectures.data?.lectures.length ?? 0;
  // The copy claims a lecture for every chapter only once every chapter has
  // one at the school, undergraduate, and postgraduate levels.
  const lectureChapters = new Set(lectures.data?.lectures.map((lecture) => lecture.slug)).size;
  // A lecture for each school, undergraduate, and postgraduate level a chapter is written at.
  const lectureSlots = chapters.reduce(
    (sum, chapter) => sum + (chapter.levels ?? chapter.available).filter((value) => value !== "research").length,
    0,
  );
  const everyLecture = lectureSlots > 0 && lectureCount >= lectureSlots;
  // One chapter at every level, to show what "four times over" means.
  const sample = chapters.find((chapter) => TIERS.every((value) => chapter.minutes[value])) ?? chapters[0];

  function readAt(value: Tier) {
    onTier(value);
    navigate(start);
  }

  return (
    <div className="min-h-0 flex-1 overflow-y-auto overscroll-contain">
      <section className="border-b border-rule bg-[radial-gradient(ellipse_at_top_right,color-mix(in_oklab,var(--accent)_9%,transparent),transparent_60%)]">
        <div className="mx-auto grid max-w-6xl items-center gap-10 px-4 pb-14 pt-10 sm:px-8 lg:grid-cols-[minmax(0,1.15fr)_minmax(0,1fr)] lg:pb-20 lg:pt-16">
          <div>
            <p className="flex items-center gap-2 text-[12.5px] font-semibold uppercase tracking-[0.14em] text-ink-3">
              <Mark size={16} />
              An open statistics book
            </p>
            <h1 className="mt-4 font-serif text-[2.5rem] font-semibold leading-[1.08] tracking-[-0.02em] text-ink text-balance sm:text-[3.2rem]">
              Statistics, four times over
            </h1>
            <p className="mt-5 max-w-[36rem] font-serif text-[1.15rem] leading-relaxed text-ink-2">
              From a table of numbers to the research frontier. Most chapters are written four times: for a school
              student, an undergraduate, a postgraduate, and someone choosing a research problem. Some topics are written
              only for the levels they belong to.
            </p>
            <p className="mt-3 max-w-[36rem] text-[14.5px] leading-relaxed text-ink-3">
              Read one level straight through for a whole book at that level, or stay on one chapter and climb. Below the
              research level, the chapters have worked problems{everyLecture ? ", a practice pool that checks your answers, and a narrated lecture" : " and a practice pool that checks your answers"}.
              {!everyLecture && lectureChapters > 0 && ` Narrated lectures are ready for ${lectureChapters} of ${chapters.length} chapters.`}
            </p>
            <div className="mt-7 flex flex-wrap gap-2.5">
              <Link to={start} className="btn btn-primary min-h-11! px-5! text-[14.5px]!">
                {started ? "Continue reading" : "Start reading"}
                <span aria-hidden>→</span>
              </Link>
              <Link to="/signin?next=%2F" className="btn btn-secondary min-h-11! px-5! text-[14.5px]!">
                Sign in
              </Link>
              <Link to="/book" className="btn btn-ghost min-h-11! px-4! text-[14.5px]!">
                Browse the contents
              </Link>
            </div>
            <dl className="mt-9 grid max-w-lg grid-cols-4 gap-4 border-t border-rule pt-5">
              <Fact value={chapters.length ? String(chapters.length) : "—"} label="chapters" />
              <Fact value="4" label="levels" />
              <Fact value={String(parts.length || 7)} label="parts" />
              <Fact value={lectureCount ? String(lectureCount) : "—"} label="lectures" />
            </dl>
          </div>

          {sample && (
            <div className="relative mx-auto w-full max-w-md lg:max-w-none" aria-label={`${sample.title}, at each level`} role="img">
              {TIERS.map((value, index) => (
                <div
                  key={value}
                  className="relative rounded-xl border border-rule-strong bg-raise p-4 shadow-[var(--shadow)] sm:p-5"
                  style={{ marginTop: index === 0 ? 0 : "-0.9rem", marginLeft: `${index * 1.1}rem`, zIndex: 10 - index }}
                >
                  <span className="absolute inset-y-3 left-0 w-[3px] rounded-r-full" style={{ background: TIER_COLOUR[value] }} />
                  <p className="flex items-center gap-2 text-[12px] font-medium text-ink-3">
                    <TierDot tier={value} />
                    {tierInfo.find((entry) => entry.tier === value)?.label ?? TIER_LABEL[value]}
                    <span className="text-ink-4">·</span>
                    <span className="tabular-nums">{sample.minutes[value] ?? "—"} min</span>
                  </p>
                  {index === 0 && (
                    <>
                      <p className="mt-2 font-serif text-[1.25rem] font-semibold leading-snug text-ink">{sample.title}</p>
                      <p className="mt-1 text-[13.5px] leading-snug text-ink-3">{sample.question}</p>
                    </>
                  )}
                  {index > 0 && (
                    <p className="mt-1 text-[13px] leading-snug text-ink-3">
                      {tierInfo.find((entry) => entry.tier === value)?.blurb}
                    </p>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      </section>

      <div className="mx-auto max-w-6xl px-4 pb-20 sm:px-8">
        <section aria-labelledby="levels" className="pt-14">
          <SectionHead id="levels" kicker="Pick your altitude" title="Four levels, one argument">
            Each level keeps the same notation and the same thread, so climbing a level adds what the one below had to
            leave out.
          </SectionHead>
          <div className="mt-6 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
            {TIERS.map((value) => {
              const info = tierInfo.find((entry) => entry.tier === value);
              const active = value === tier;
              return (
                <button
                  key={value}
                  type="button"
                  onClick={() => readAt(value)}
                  className="group flex flex-col rounded-xl border border-rule bg-raise p-4 text-left transition-[border-color,box-shadow] hover:border-rule-strong hover:shadow-[var(--shadow)]"
                >
                  <span className="h-1 w-10 rounded-full" style={{ background: TIER_COLOUR[value] }} />
                  <span className="mt-3 flex items-center gap-2 text-[15px] font-semibold text-ink">
                    {info?.label ?? TIER_LABEL[value]}
                    {active && <span className="text-[11.5px] font-medium text-ink-4">Your level</span>}
                  </span>
                  <span className="mt-1 flex-1 text-[13.5px] leading-snug text-ink-3">{info?.blurb}</span>
                  <span className="mt-4 text-[13px] font-medium text-accent group-hover:underline">Read at this level →</span>
                </button>
              );
            })}
          </div>
        </section>

        <section aria-labelledby="parts" className="pt-16">
          <SectionHead id="parts" kicker="The contents" title={`${parts.length || "Seven"} parts, in order`}>
            The book runs from describing data to the questions statistics asks inside language models. Each chapter
            names the question it inherits and the one it hands on.
          </SectionHead>
          <ol className="mt-6 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {shelf.map((part) => {
              const { number, name } = splitPart(part.part);
              const first = part.chapters[0];
              return (
                <li key={part.part} className="flex flex-col rounded-xl border border-rule bg-raise p-4">
                  <p className="text-[12px] font-medium text-ink-4">
                    Part {number} · {part.chapters.length} chapters
                  </p>
                  <p className="mt-1 font-serif text-[1.15rem] font-semibold leading-snug text-ink">{name}</p>
                  <ul className="mt-2 flex-1 space-y-1">
                    {part.chapters.map((chapter) => (
                      <li key={chapter.slug}>
                        <Link
                          to={`/book/${chapter.slug}`}
                          className="flex items-baseline gap-2 text-[13.5px] leading-snug text-ink-2 hover:text-accent"
                        >
                          <span className="w-5 shrink-0 text-[12px] tabular-nums text-ink-4">{numbers.get(chapter.slug)}</span>
                          {chapter.title}
                        </Link>
                      </li>
                    ))}
                  </ul>
                  {first && (
                    <Link to={`/book/${first.slug}`} className="mt-3 text-[13px] font-medium text-accent hover:underline">
                      Start part {number} →
                    </Link>
                  )}
                </li>
              );
            })}
          </ol>
        </section>

        <section aria-labelledby="lectures" className="pt-16">
          <SectionHead
            id="lectures"
            kicker="Watch"
            title="Narrated lectures"
            action={
              <Link to="/lectures" className="text-[13px] font-medium text-accent hover:underline">
                All lectures →
              </Link>
            }
          >
            {everyLecture
              ? "Every chapter has a lecture at each school, undergraduate, and postgraduate level it's written at, with captions."
              : `Each lecture is narrated at the school, undergraduate, or postgraduate level, with captions.${
                  lectureCount > 0 ? ` ${lectureCount} of ${lectureSlots} are ready.` : ""
                }`}{" "}
            Watch one beside the text, or present its slides to a class.
          </SectionHead>
          {featured.length > 0 ? (
            <ul className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
              {featured.map((lecture) => (
                <li key={`${lecture.slug}-${lecture.tier}`}>
                  <LectureTile lecture={lecture} />
                </li>
              ))}
            </ul>
          ) : (
            <div className="mt-6 grid gap-4 sm:grid-cols-3" aria-busy={lectures.loading}>
              {[0, 1, 2].map((index) => (
                <div
                  key={index}
                  className="flex aspect-video items-center justify-center rounded-xl border border-dashed border-rule-strong bg-chrome text-center text-[13px] text-ink-4"
                >
                  {lectures.loading ? "" : index === 1 ? "Lectures appear here as they're recorded." : ""}
                </div>
              ))}
            </div>
          )}
        </section>

        <section aria-labelledby="classes" className="pt-16">
          <SectionHead id="classes" kicker="For classes" title="Teach from it, or learn with your teacher">
            Signing in adds a teacher's view and a student's view on top of the same book.
          </SectionHead>
          <div className="mt-6 grid gap-4 md:grid-cols-2">
            <Audience
              title="Teachers"
              points={[
                "See the whole book through a class, and choose the sections, lecture slides, and problems it covers.",
                "Present a lesson full screen, with the lecture, the text, problems to reveal, and speaker notes.",
                "Follow each student's progress, and see who asked for help.",
              ]}
            />
            <Audience
              title="Students"
              points={[
                "Join a class with the code your teacher gives you.",
                "Read My course: only what your teacher shared, at your level, with the full book a click away.",
                "Check your answers as you go, and ask for help on a problem.",
              ]}
            />
          </div>
          <div className="mt-6 flex flex-wrap gap-2.5">
            <Link to="/signin?next=%2F" className="btn btn-primary">
              Sign in
            </Link>
            <Link to="/register" className="btn btn-secondary">
              Create a student account
            </Link>
          </div>
        </section>

        <footer className="mt-20 border-t border-rule pt-6 text-[13px] leading-relaxed text-ink-3">
          <p className="max-w-3xl">
            The school level follows a class 12 statistics syllabus. The undergraduate level follows Wackerly,
            Mendenhall, and Scheaffer, and Weiss. The postgraduate level follows Casella and Berger, and Marden's{" "}
            <em>Mathematical Statistics</em>. The research level follows the literature, and every paper it names
            carries a link.
          </p>
        </footer>
      </div>
    </div>
  );
}

/**
 * A spread of lectures: one per part where it can, across the three levels
 * in turn, so the page shows the range of the book rather than its first
 * chapter three times.
 */
function pickFeatured(all: LectureListing[]): LectureListing[] {
  const out: LectureListing[] = [];
  const usedParts = new Set<string>();
  const usedChapters = new Set<string>();
  for (const lecture of all) {
    if (out.length >= FEATURED) break;
    if (usedParts.has(lecture.part) || usedChapters.has(lecture.slug)) continue;
    usedParts.add(lecture.part);
    usedChapters.add(lecture.slug);
    out.push(lecture);
  }
  for (const lecture of all) {
    if (out.length >= FEATURED) break;
    if (!out.includes(lecture) && !usedChapters.has(lecture.slug)) {
      usedChapters.add(lecture.slug);
      out.push(lecture);
    }
  }
  for (const lecture of all) {
    if (out.length >= FEATURED) break;
    if (!out.includes(lecture)) out.push(lecture);
  }
  return out;
}

/** A lecture as a poster card, which opens it in the book, playing. */
export function LectureTile({
  lecture,
  note,
}: {
  lecture: LectureSummary & { chapter_title: string; chapter_index?: number };
  note?: string;
}) {
  return (
    <Link
      to={`/book/${lecture.slug}?tier=${lecture.tier}#lecture`}
      className="group block overflow-hidden rounded-xl border border-rule bg-raise transition-[border-color,box-shadow] hover:border-rule-strong hover:shadow-[var(--shadow)]"
    >
      <span className="relative block aspect-video bg-black">
        {lecture.poster && (
          <img src={lecture.poster} alt="" loading="lazy" className="h-full w-full object-cover opacity-90 transition-opacity group-hover:opacity-100" />
        )}
        <span className="absolute inset-0 flex items-center justify-center">
          <span className="flex size-10 items-center justify-center rounded-full bg-white/90 text-black shadow-md transition-transform group-hover:scale-105">
            <svg width="15" height="15" viewBox="0 0 14 14" aria-hidden>
              <path d="M4 2.5v9l7.5-4.5z" fill="currentColor" />
            </svg>
          </span>
        </span>
        <span className="absolute bottom-2 right-2 rounded bg-black/70 px-1.5 py-0.5 text-[11.5px] font-medium tabular-nums text-white">
          {minutes(lecture.duration)}
        </span>
      </span>
      <span className="block p-3.5">
        <span className="flex items-center gap-1.5 text-[12px] text-ink-3">
          <TierDot tier={lecture.tier} />
          {TIER_LABEL[lecture.tier]}
          {lecture.chapter_index ? ` · Chapter ${lecture.chapter_index}` : ""} · {lecture.sections} sections
        </span>
        <span className="mt-1 block text-[14.5px] font-medium leading-snug text-ink group-hover:text-accent">
          {lecture.chapter_title}
        </span>
        {note && <span className="mt-0.5 block truncate text-[12.5px] text-ink-3">{note}</span>}
      </span>
    </Link>
  );
}

function Fact({ value, label }: { value: string; label: string }) {
  return (
    <div>
      <dt className="sr-only">{label}</dt>
      <dd>
        <span className="block font-serif text-[1.6rem] font-semibold tabular-nums leading-none text-ink">{value}</span>
        <span className="mt-1 block text-[12.5px] text-ink-3">{label}</span>
      </dd>
    </div>
  );
}

function SectionHead({
  id,
  kicker,
  title,
  action,
  children,
}: {
  id: string;
  kicker: string;
  title: string;
  action?: ReactNode;
  children: ReactNode;
}) {
  return (
    <div className="flex flex-wrap items-end gap-x-6 gap-y-2">
      <div className="min-w-0 flex-[1_1_28rem]">
        <p className="text-[12px] font-semibold uppercase tracking-[0.14em] text-accent">{kicker}</p>
        <h2 id={id} className="mt-1 font-serif text-[1.7rem] font-semibold leading-tight tracking-[-0.01em] text-ink">
          {title}
        </h2>
        <p className="mt-1.5 max-w-2xl text-[14.5px] leading-snug text-ink-3">{children}</p>
      </div>
      {action}
    </div>
  );
}

function Audience({ title, points }: { title: string; points: string[] }) {
  return (
    <div className="rounded-xl border border-rule bg-raise p-5">
      <p className="text-[15px] font-semibold text-ink">{title}</p>
      <ul className="mt-3 space-y-2">
        {points.map((point) => (
          <li key={point} className="flex gap-2.5 text-[14px] leading-snug text-ink-2">
            <span aria-hidden className="mt-[7px] size-1.5 shrink-0 rounded-full bg-accent" />
            {point}
          </li>
        ))}
      </ul>
    </div>
  );
}
