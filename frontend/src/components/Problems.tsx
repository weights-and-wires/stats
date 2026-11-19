import { Fragment, createContext, useCallback, useContext, useEffect, useId, useMemo, useState, type ReactNode } from "react";

import Markdown from "./Markdown";
import RevealDialog from "./RevealDialog";
import { useAuth } from "../lib/auth";
import {
  ApiError,
  solutionsApi,
  type Difficulty,
  type Problem,
  type ProblemKind,
  type ProblemOutcome,
  type ProblemPart,
  type ProblemRecord,
  type ProblemRef,
  type ProblemTally,
  type ProblemType,
  type Tier,
} from "../lib/api";

const LETTERS = "ABCDEFGHIJ";

/** How many pool problems show at first, and how many more each "Solve more" adds. */
export const PRACTICE_STEP = 5;

type Part = ProblemPart;

const PARTS: Part[] = ["hint", "answer", "solution"];

/** Extra controls for one problem's card, such as a student's own status for it. */
export type ProblemFooter = (kind: ProblemKind, index: number) => ReactNode;

export const TYPE_LABEL: Record<ProblemType, string> = {
  mcq: "Single choice",
  msq: "Multiple select",
  nat: "Numerical",
  short: "Short answer",
  proof: "Proof",
};

export const DIFFICULTY_LABEL: Record<Difficulty, string> = { 1: "Routine", 2: "Standard", 3: "Hard" };

export const STYLE_LABEL: Record<string, string> = {
  cbse: "CBSE",
  isc: "ISC",
  jee: "JEE",
  jam: "IIT JAM",
  gate: "GATE",
  isi: "ISI",
  cmi: "CMI",
  qual: "Qualifying exam",
  textbook: "Textbook",
  applied: "Applied",
};

/* ------------------------------------------------------------------------
   Checking an answer.
   ------------------------------------------------------------------------ */

/**
 * Whether a problem's answer is checked here: a choice problem with its
 * letters, or a number. The server says so in `checkable`, since only a
 * teacher gets the letters and the value with the chapter.
 */
export function checkable(problem: Problem): boolean {
  if (typeof problem.checkable === "boolean") return problem.checkable;
  if ((problem.type === "mcq" || problem.type === "msq") && problem.correct.length > 0 && problem.choices.length > 0) {
    return true;
  }
  return problem.type === "nat" && problem.numeric !== null;
}

/** A typed number, allowing a fraction such as `3/8`, a leading `+`, and a comma for the decimal point. */
export function parseNumber(text: string): number | null {
  const cleaned = text.trim().replace(/\s+/g, "").replace(/,/g, ".").replace(/^\+/, "");
  if (!cleaned) return null;
  const fraction = /^(-?\d+(?:\.\d+)?)\/(-?\d+(?:\.\d+)?)$/.exec(cleaned);
  if (fraction) {
    const bottom = Number(fraction[2]);
    return bottom === 0 ? null : Number(fraction[1]) / bottom;
  }
  if (!/^-?(\d+\.?\d*|\.\d+)(e-?\d+)?$/i.test(cleaned)) return null;
  const value = Number(cleaned);
  return Number.isFinite(value) ? value : null;
}

export function isCorrect(problem: Problem, answer: string | string[]): boolean {
  if (problem.type === "nat" && problem.numeric) {
    const value = parseNumber(typeof answer === "string" ? answer : "");
    // A hair of slack so a value typed at the tolerance's edge isn't lost to rounding.
    return value !== null && Math.abs(value - problem.numeric.value) <= problem.numeric.tolerance + 1e-9;
  }
  const picked = [...(Array.isArray(answer) ? answer : [answer])].filter(Boolean).sort();
  const wanted = [...problem.correct].sort();
  return picked.length === wanted.length && picked.every((letter, i) => letter === wanted[i]);
}

/* ------------------------------------------------------------------------
   The record: what a signed-in student has answered, opened, and solved.
   ------------------------------------------------------------------------ */

const CREDIT: Record<ProblemOutcome, number> = { own: 1, hint: 0.75, answer: 0.25, solution: 0, tried: 0 };

/**
 * What every card needs to know about the reader. `served` means the parts
 * come from the server one at a time rather than with the chapter, which is
 * everyone but a teacher. `recorded` means the server keeps a record, which
 * is a signed-in student with a chapter to record it under.
 */
type Ledger = {
  slug?: string;
  served: boolean;
  recorded: boolean;
  records: Record<ProblemRef, ProblemRecord>;
  save: (record: ProblemRecord) => void;
};

const LedgerContext = createContext<Ledger>({ served: false, recorded: false, records: {}, save: () => undefined });

/** The server's `tally`, worked out again from the records the page holds. */
export function tallyOf(records: Iterable<ProblemRecord>): ProblemTally {
  const tally: ProblemTally = {
    own: 0,
    hint: 0,
    answer: 0,
    solution: 0,
    tried: 0,
    touched: 0,
    solved: 0,
    first_try: 0,
    hints: 0,
    answers: 0,
    solutions: 0,
    credit: 0,
  };
  const helped = (record: ProblemRecord, part: Part) => {
    const at = record.revealed[part];
    return !!at && (!record.solved_at || at <= record.solved_at);
  };
  for (const record of records) {
    if (!record.outcome) continue;
    tally[record.outcome] += 1;
    tally.touched += 1;
    tally.credit += CREDIT[record.outcome];
    if (record.solved_at) tally.solved += 1;
    if (record.solved_try === 1) tally.first_try += 1;
    if (helped(record, "hint")) tally.hints += 1;
    if (helped(record, "answer")) tally.answers += 1;
  }
  tally.solutions = tally.solution;
  return tally;
}

/** What a problem nobody has touched keeps shut. The server's `locked` says the same. */
function freshLocks(paper: boolean, hasHint: boolean): Partial<Record<Part, string>> {
  return {
    ...(hasHint ? { hint: `${paper ? "Submit" : "Check"} an answer first to unlock the hint.` } : {}),
    answer: `${paper ? "Submit" : "Answer"} twice to unlock the answer.`,
    solution: paper
      ? "Compare with the answer first. The solution unlocks if you got it wrong."
      : "The solution unlocks after the answer.",
  };
}

/* ------------------------------------------------------------------------
   The problem sets.
   ------------------------------------------------------------------------ */

type Props = {
  problems: { classwork: Problem[]; homework: Problem[]; practice?: Problem[] };
  /** The chapter the problems come from, which the server needs to serve and record each part. */
  slug?: string;
  /** The tier the problems belong to, which names each one's ref as `tier:kind:index`. */
  tier?: Tier;
  /** Each problem's ref by kind and position, when the problems are a lesson's pick rather than a whole tier. */
  refs?: Partial<Record<ProblemKind, ProblemRef[]>>;
  footer?: ProblemFooter;
  /** How many pool problems show first. */
  practiceVisible?: number;
  /** Whether "Solve more" can show the rest of the pool. */
  practiceMore?: boolean;
  /**
   * Called each time a student answers: `correct` is a checked answer's
   * verdict, or a written answer's own mark, and false for a written answer
   * not yet marked. `revealed` says the solution was open before it was
   * solved, so a right answer earns nothing.
   */
  onCheck?: (ref: ProblemRef, correct: boolean, revealed: boolean) => void;
  /** A line at the top of the homework, such as when it's due. */
  homeworkNote?: ReactNode;
  /** Fetches the student's record again whenever this changes, such as after a lesson mark. */
  reloadOn?: unknown;
};

/**
 * The problems at the end of a tier: classwork, homework, then the practice
 * pool.
 *
 * Every problem has an answer box, and its hint, answer, and solution open
 * one at a time as the student keeps answering: the first wrong answer opens
 * the hint, the second the answer, and the third the solution. A written
 * problem opens the answer on the second submit, the student marks
 * themselves against it, and only "I got it wrong" opens the solution. The
 * answer and the solution each ask "are you sure?" first. The server serves
 * each part, records every answer, and scores the problem by what was open
 * before it was solved; the backend's `solutions` module has the rules. A
 * teacher gets every part with the chapter, opens them freely, and nothing
 * they do is kept.
 *
 * Each card carries `data-problem` with its ref, so the study tracker can
 * tell which problem is being worked on.
 *
 * The pool shows `practiceVisible` problems at first, five unless a lesson
 * says otherwise, and "Solve more" adds five at a time. The reader can
 * narrow it by type and difficulty.
 */
export default function Problems({
  problems,
  slug,
  tier,
  refs,
  footer,
  practiceVisible = PRACTICE_STEP,
  practiceMore = true,
  onCheck,
  homeworkNote,
  reloadOn,
}: Props) {
  const refOf = (kind: ProblemKind, index: number): ProblemRef | null =>
    refs?.[kind]?.[index] ?? (tier ? `${tier}:${kind}:${index}` : null);

  const { user } = useAuth();
  const served = user?.role !== "teacher";
  const recorded = !!user && served && !!slug;

  const [records, setRecords] = useState<Record<ProblemRef, ProblemRecord>>({});
  useEffect(() => {
    if (!recorded || !slug) {
      setRecords({});
      return;
    }
    let live = true;
    solutionsApi
      .record(slug)
      .then((found) => {
        if (live) setRecords(found.problems);
      })
      .catch(() => undefined);
    return () => {
      live = false;
    };
  }, [recorded, slug, user?.id, reloadOn]);
  const save = useCallback((record: ProblemRecord) => setRecords((current) => ({ ...current, [record.ref]: record })), []);
  const ledger = useMemo<Ledger>(() => ({ slug, served, recorded, records, save }), [slug, served, recorded, records, save]);

  const common = { refOf, onCheck };
  return (
    <LedgerContext.Provider value={ledger}>
      <Fragment key={user?.id ?? "anon"}>
        {recorded && problems.classwork.length + problems.homework.length + (problems.practice?.length ?? 0) > 0 && (
          <Tally tally={tallyOf(Object.values(records))} />
        )}
        <ProblemSet
          kind="classwork"
          title="Classwork"
          lead="Work each one on paper, then put your answer in the box. The hint, the answer, and the worked solution open one at a time as you keep trying."
          problems={problems.classwork}
          footer={footer}
          {...common}
        />
        <ProblemSet
          kind="homework"
          title="Homework"
          lead="Answer each one in the box. A wrong answer opens the hint, a second the answer, and a third the worked solution."
          problems={problems.homework}
          footer={footer}
          note={homeworkNote}
          {...common}
        />
        {problems.practice && problems.practice.length > 0 && (
          <Practice
            problems={problems.practice}
            visible={practiceVisible}
            more={practiceMore}
            footer={footer}
            {...common}
          />
        )}
      </Fragment>
    </LedgerContext.Provider>
  );
}

function credit(value: number): string {
  return Number.isInteger(value) ? String(value) : value.toFixed(2).replace(/0$/, "");
}

/** The student's own count for the chapter, and what each way of solving earns. */
function Tally({ tally }: { tally: ProblemTally }) {
  const items: [string, number, string][] = [
    ["Solved", tally.solved, "text-good"],
    ["first try", tally.first_try, "text-good"],
    ["with the hint", tally.hint, "text-warn"],
    ["after the answer", tally.answer, "text-warn"],
    ["Solutions viewed", tally.solutions, tally.solutions > 0 ? "text-bad" : ""],
  ];
  return (
    <section aria-label="Your problems in this chapter" className="mt-14 rounded-lg bg-chrome px-4 py-3 text-[13.5px] shadow-[inset_0_0_0_1px_var(--rule)]">
      {tally.touched > 0 ? (
        <p className="flex flex-wrap items-baseline gap-x-2 gap-y-1 text-ink-2">
          <span className="font-medium text-ink">In this chapter:</span>
          {items.map(([label, value, tone], i) => (
            <Fragment key={label}>
              {i > 0 && (
                <span className="text-ink-4" aria-hidden>
                  ·
                </span>
              )}
              <span>
                {label}: <span className={`font-semibold tabular-nums ${tone}`}>{value}</span>
              </span>
            </Fragment>
          ))}
          <span className="text-ink-4" aria-hidden>
            ·
          </span>
          <span>
            credit <span className="font-semibold tabular-nums">{credit(tally.credit)}</span> of {tally.touched}
          </span>
        </p>
      ) : (
        <p className="text-ink-2">Your record of these problems starts with your first answer.</p>
      )}
      <p className="mt-1 text-[12.5px] text-ink-3">
        A problem solved on your own earns full credit, with the hint three quarters, after the answer a quarter, and
        none once you've opened its solution. Your teacher sees every answer you give and what you opened.
      </p>
    </section>
  );
}

type Common = {
  refOf: (kind: ProblemKind, index: number) => ProblemRef | null;
  onCheck?: (ref: ProblemRef, correct: boolean, revealed: boolean) => void;
  footer?: ProblemFooter;
};

function SetHeading({ id, title, count }: { id: string; title: string; count: string }) {
  return (
    <div className="mb-1 flex items-baseline gap-3">
      <h2 id={`${id}-title`} className="min-w-0 flex-1 font-serif text-[1.4rem] font-semibold text-ink">
        {title}
      </h2>
      <span className="text-[12.5px] tabular-nums text-ink-4">{count}</span>
    </div>
  );
}

function plural(n: number, word: string): string {
  return `${n} ${word}${n === 1 ? "" : "s"}`;
}

function ProblemSet({
  kind,
  title,
  lead,
  problems,
  refOf,
  onCheck,
  footer,
  note,
}: Common & { kind: ProblemKind; title: string; lead: string; problems: Problem[]; note?: ReactNode }) {
  if (problems.length === 0) return null;
  return (
    <section id={kind} className="mt-14 scroll-mt-16 border-t border-rule pt-8" aria-labelledby={`${kind}-title`}>
      <SetHeading id={kind} title={title} count={plural(problems.length, "problem")} />
      {note && <p className="mb-1 text-[14px]">{note}</p>}
      <p className="mb-5 text-[14px] text-ink-3">{lead}</p>
      <ol className="space-y-4">
        {problems.map((problem, index) => {
          const ref = refOf(kind, index);
          return (
            <ProblemCard
              key={ref ?? index}
              n={index + 1}
              problem={problem}
              problemRef={ref}
              footer={footer?.(kind, index)}
              onCheck={ref && onCheck ? (correct, revealed) => onCheck(ref, correct, revealed) : undefined}
            />
          );
        })}
      </ol>
    </section>
  );
}

function Practice({
  problems,
  visible,
  more,
  refOf,
  onCheck,
  footer,
}: Common & { problems: Problem[]; visible: number; more: boolean }) {
  const [type, setType] = useState<ProblemType | "all">("all");
  const [level, setLevel] = useState<Difficulty | "all">("all");
  const [shown, setShown] = useState(Math.max(1, visible));
  useEffect(() => setShown(Math.max(1, visible)), [visible]);

  // Without "Solve more", the pool is what shows first, and nothing else.
  const pool = useMemo(
    () => problems.map((problem, index) => ({ problem, index })).slice(0, more ? undefined : Math.max(1, visible)),
    [problems, more, visible],
  );
  const types = (Object.keys(TYPE_LABEL) as ProblemType[]).filter((t) => pool.some((p) => p.problem.type === t));
  const levels = ([1, 2, 3] as Difficulty[]).filter((d) => pool.some((p) => p.problem.difficulty === d));
  const matching = pool.filter(
    (p) => (type === "all" || p.problem.type === type) && (level === "all" || p.problem.difficulty === level),
  );
  const list = matching.slice(0, shown);
  const left = matching.length - list.length;

  return (
    <section id="practice" className="mt-14 scroll-mt-16 border-t border-rule pt-8" aria-labelledby="practice-title">
      <SetHeading id="practice" title="Practice" count={plural(pool.length, "problem")} />
      <p className="mb-4 text-[14px] text-ink-3">
        {more ? `Start with ${Math.min(visible, pool.length)}. When you want more, choose Solve more.` : "Work each one on paper first."}{" "}
        Choice and numerical answers are checked here; for the others, write your answer and compare it with ours.
      </p>

      {(types.length > 1 || levels.length > 1) && (
        <div className="mb-5 space-y-2">
          {types.length > 1 && (
            <ChipRow
              label="Type"
              value={type}
              onChange={(value) => setType(value as ProblemType | "all")}
              options={[{ value: "all", label: "All" }, ...types.map((t) => ({ value: t, label: TYPE_LABEL[t] }))]}
            />
          )}
          {levels.length > 1 && (
            <ChipRow
              label="Difficulty"
              value={String(level)}
              onChange={(value) => setLevel(value === "all" ? "all" : (Number(value) as Difficulty))}
              options={[
                { value: "all", label: "All" },
                ...levels.map((d) => ({ value: String(d), label: DIFFICULTY_LABEL[d] })),
              ]}
            />
          )}
        </div>
      )}

      {list.length === 0 ? (
        <p className="rounded-lg bg-chrome px-4 py-3 text-[14px] text-ink-3 shadow-[inset_0_0_0_1px_var(--rule)]">
          No problem in the pool matches these filters.
        </p>
      ) : (
        <ol className="space-y-4">
          {list.map(({ problem, index }) => {
            const ref = refOf("practice", index);
            return (
              <ProblemCard
                key={ref ?? index}
                n={index + 1}
                problem={problem}
                problemRef={ref}
                tags
                footer={footer?.("practice", index)}
                onCheck={ref && onCheck ? (correct, revealed) => onCheck(ref, correct, revealed) : undefined}
              />
            );
          })}
        </ol>
      )}

      <div className="mt-5 flex flex-wrap items-center gap-3">
        {more && left > 0 && (
          <button type="button" className="btn btn-secondary" onClick={() => setShown((n) => n + PRACTICE_STEP)}>
            Solve more
          </button>
        )}
        <p className="text-[12.5px] tabular-nums text-ink-4" aria-live="polite">
          Showing {list.length} of {matching.length}
          {matching.length !== pool.length ? ` matching, from ${pool.length}` : ""}
        </p>
      </div>
    </section>
  );
}

function ChipRow({
  label,
  value,
  options,
  onChange,
}: {
  label: string;
  value: string;
  options: { value: string; label: string }[];
  onChange: (value: string) => void;
}) {
  return (
    <div role="group" aria-label={label} className="flex flex-wrap items-center gap-1.5">
      <span className="mr-1 w-20 shrink-0 text-[12.5px] font-medium text-ink-3">{label}</span>
      {options.map((option) => {
        const active = option.value === value;
        return (
          <button
            key={option.value}
            type="button"
            aria-pressed={active}
            onClick={() => onChange(option.value)}
            className={`min-h-8 rounded-full px-3 text-[12.5px] font-medium transition-colors ${
              active
                ? "bg-[color-mix(in_oklab,var(--tier)_14%,transparent)] text-ink shadow-[inset_0_0_0_1.5px_color-mix(in_oklab,var(--tier)_60%,transparent)]"
                : "text-ink-3 shadow-[inset_0_0_0_1px_var(--rule-strong)] hover:text-ink"
            }`}
          >
            {option.label}
          </button>
        );
      })}
    </div>
  );
}

/* ------------------------------------------------------------------------
   One problem.
   ------------------------------------------------------------------------ */

const PART_LABEL: Record<Part, string> = { hint: "hint", answer: "answer", solution: "solution" };

function failureText(caught: unknown): string {
  return caught instanceof ApiError ? caught.message : "That didn't go through. Check your connection and try again.";
}

/**
 * One problem: its answer box, then its hint, answer, and solution behind
 * buttons that open in turn.
 *
 * A teacher's card has every part already and opens each one at once. A
 * student's card fetches each part when it first opens, once the server's
 * record says the ladder has reached it; a shut part's button says what
 * opens it. Before the answer or the solution first opens, a dialog asks the
 * student to keep trying instead, unless the problem is already solved.
 */
function ProblemCard({
  n,
  problem,
  problemRef,
  tags = false,
  footer,
  onCheck,
}: {
  n: number;
  problem: Problem;
  problemRef: ProblemRef | null;
  tags?: boolean;
  footer?: ReactNode;
  onCheck?: (correct: boolean, revealed: boolean) => void;
}) {
  const ledger = useContext(LedgerContext);
  const inline = !ledger.served && problem.answer !== null;
  const record = problemRef ? ledger.records[problemRef] : undefined;
  const paper = !checkable(problem);
  const hasHint = problem.has_hint ?? !!problem.hint;
  const reasonId = useId();

  // Parts fetched so far. A teacher's card has them all with the chapter,
  // read afresh each render, since the reader may only be known after the
  // card first renders.
  const [fetched, setTexts] = useState<Partial<Record<Part, string>>>({});
  const [fetchedLetters, setCorrectLetters] = useState<string[]>([]);
  const texts: Partial<Record<Part, string>> = inline
    ? { hint: problem.hint ?? undefined, answer: problem.answer ?? undefined, solution: problem.solution ?? undefined }
    : fetched;
  const correctLetters = inline ? problem.correct : fetchedLetters;
  const [open, setOpen] = useState<Set<Part>>(new Set());
  const [asking, setAsking] = useState<Part | null>(null);
  const [busy, setBusy] = useState<Part | null>(null);
  const [error, setError] = useState<string | null>(null);

  const locks: Partial<Record<Part, string>> = inline || !ledger.recorded ? {} : (record?.locked ?? freshLocks(paper, hasHint));
  const solved = !!record?.solved_at;

  function close(part: Part) {
    setOpen((current) => {
      const next = new Set(current);
      next.delete(part);
      return next;
    });
  }

  function toggle(part: Part) {
    setError(null);
    if (open.has(part)) close(part);
    else if (texts[part] !== undefined) setOpen((current) => new Set(current).add(part));
    else if (part !== "hint" && !solved && !record?.revealed[part]) setAsking(part);
    else void fetchPart(part);
  }

  async function fetchPart(part: Part) {
    if (!ledger.slug || !problemRef) {
      setError("This problem can't be opened here.");
      setAsking(null);
      return;
    }
    setBusy(part);
    try {
      const result = await solutionsApi.reveal(ledger.slug, problemRef, part);
      setTexts((current) => ({ ...current, [part]: result.text }));
      if (result.correct) setCorrectLetters(result.correct);
      if (result.record) ledger.save(result.record);
      setOpen((current) => new Set(current).add(part));
    } catch (caught) {
      setError(failureText(caught));
    } finally {
      setBusy(null);
      setAsking(null);
    }
  }

  /** Keeps the record the server sent back, and tells the lesson. */
  function answered(next: ProblemRecord | null, correct: boolean) {
    if (next) ledger.save(next);
    onCheck?.(correct, next?.outcome === "solution");
  }

  const offered = PARTS.filter((part) => part !== "hint" || hasHint);
  const firstLocked = offered.find((part) => locks[part]);

  return (
    <li data-problem={problemRef ?? undefined} className={`card px-4 py-4 sm:px-5 ${open.size > 0 ? "is-open" : ""}`}>
      <div className="flex items-baseline gap-3">
        <span className="w-5 shrink-0 text-[12.5px] tabular-nums text-ink-4">{n}</span>
        <h3 className="min-w-0 flex-1 font-serif text-[1.08rem] font-semibold leading-snug text-ink">
          <Markdown variant="inline">{problem.title}</Markdown>
        </h3>
        {record && <OutcomeMark record={record} />}
      </div>
      {tags && <Tags problem={problem} />}

      <div className="mt-2 pl-8 text-[0.98rem] leading-relaxed text-ink-2">
        <Markdown variant="plain">{problem.problem}</Markdown>
        {!paper ? (
          <Checker
            problem={problem}
            problemRef={problemRef}
            served={!inline}
            correctLetters={open.has("answer") ? correctLetters : []}
            record={record}
            onAnswered={answered}
          />
        ) : (
          <>
            {problem.choices.length > 0 && (
              <ol className="mt-3 space-y-1.5">
                {problem.choices.map((choice, index) => (
                  <li key={index} className="flex gap-2.5">
                    <span className="w-4 shrink-0 font-sans text-[12.5px] font-semibold text-ink-3">{LETTERS[index]}.</span>
                    <span className="min-w-0 flex-1">
                      <Markdown variant="inline">{choice}</Markdown>
                    </span>
                  </li>
                ))}
              </ol>
            )}
            <Written
              problemRef={problemRef}
              served={!inline}
              record={record}
              answerSeen={!!record?.revealed.answer || open.has("answer")}
              onAnswered={answered}
            />
          </>
        )}
      </div>

      <div className="mt-3 flex flex-wrap items-center gap-2 pl-8">
        {offered.map((part) => {
          const shut = !!locks[part];
          return (
            <button
              key={part}
              type="button"
              onClick={() => toggle(part)}
              disabled={shut || busy !== null}
              aria-expanded={open.has(part)}
              aria-describedby={shut ? reasonId : undefined}
              title={locks[part]}
              className="btn btn-ghost min-h-8! px-2.5! shadow-[inset_0_0_0_1px_var(--rule-strong)] disabled:opacity-55"
            >
              {shut && <LockIcon />}
              {busy === part ? "Opening…" : `${open.has(part) ? "Hide" : "Show"} ${PART_LABEL[part]}`}
            </button>
          );
        })}
      </div>
      {firstLocked && (
        <p id={reasonId} className="mt-2 pl-8 text-[12.5px] text-ink-3" aria-live="polite">
          {locks[firstLocked]}
        </p>
      )}
      {error && (
        <p role="alert" className="mt-2 pl-8 text-[12.5px] text-bad">
          {error}
        </p>
      )}

      {open.has("hint") && texts.hint && (
        <Reveal label="Hint">
          <Markdown variant="plain">{texts.hint}</Markdown>
        </Reveal>
      )}
      {open.has("answer") && texts.answer && (
        <Reveal label="Answer">
          <Markdown variant="plain">{texts.answer}</Markdown>
        </Reveal>
      )}
      {paper && ledger.recorded && open.has("answer") && record && !record.self_mark && !solved && (
        <SelfMark problemRef={problemRef} onAnswered={answered} />
      )}
      {open.has("solution") && texts.solution && (
        <Reveal label="Solution">
          <Markdown variant="plain">{texts.solution}</Markdown>
        </Reveal>
      )}
      {footer && <div className="mt-3 border-t border-rule pt-3 sm:pl-8">{footer}</div>}

      {asking && (
        <RevealDialog
          title={`Look at the ${PART_LABEL[asking]}?`}
          confirmLabel={`Show ${PART_LABEL[asking]}`}
          busy={busy === asking}
          onConfirm={() => void fetchPart(asking)}
          onCancel={() => setAsking(null)}
        >
          <p>
            Are you sure you want to look at the {PART_LABEL[asking]}?
            {ledger.recorded ? " It will be marked on this problem and your teacher will see it." : ""}
          </p>
          <p className="text-ink-3">
            {paper && asking === "answer"
              ? "Compare it with your own answer, then say whether you got it right."
              : asking === "answer"
                ? "Solving it after seeing the answer earns a quarter of the credit."
                : "Once you've seen the solution, this problem earns no credit."}
          </p>
        </RevealDialog>
      )}
    </li>
  );
}

function LockIcon() {
  return (
    <svg aria-hidden viewBox="0 0 16 16" className="size-3.5 opacity-70" fill="none" stroke="currentColor" strokeWidth="1.5">
      <rect x="3.5" y="7" width="9" height="6.5" rx="1.2" />
      <path d="M5.5 7V5a2.5 2.5 0 0 1 5 0v2" />
    </svg>
  );
}

/** How the problem counts for the student, from the server's record. */
function OutcomeMark({ record }: { record: ProblemRecord }) {
  const good = "text-good shadow-[inset_0_0_0_1px_color-mix(in_oklab,var(--good)_45%,transparent)]";
  const warn = "text-warn shadow-[inset_0_0_0_1px_color-mix(in_oklab,var(--warn)_45%,transparent)]";
  const bad = "text-bad shadow-[inset_0_0_0_1px_color-mix(in_oklab,var(--bad)_45%,transparent)]";
  const plain = "text-ink-3 shadow-[inset_0_0_0_1px_var(--rule-strong)]";
  const [label, tone] =
    record.outcome === "solution"
      ? ["Solution viewed", bad]
      : record.outcome === "own"
        ? [record.solved_try === 1 ? "Solved first try" : "Solved on your own", good]
        : record.outcome === "hint"
          ? ["Solved with the hint", warn]
          : record.outcome === "answer"
            ? ["Solved after the answer", warn]
            : record.self_mark === "wrong"
              ? ["Marked wrong", plain]
              : record.tries > 0
                ? [`${record.tries} ${record.tries === 1 ? "try" : "tries"}`, plain]
                : [null, ""];
  if (!label) return null;
  return (
    <span className={`shrink-0 self-start rounded-full px-2 py-0.5 font-sans text-[11.5px] font-medium ${tone}`}>
      {label}
    </span>
  );
}

function Tags({ problem }: { problem: Problem }) {
  const items = [
    problem.type ? TYPE_LABEL[problem.type] : null,
    problem.difficulty ? DIFFICULTY_LABEL[problem.difficulty] : null,
    problem.style ? (STYLE_LABEL[problem.style] ?? problem.style) : null,
  ].filter(Boolean) as string[];
  if (items.length === 0 && problem.topics.length === 0) return null;
  return (
    <p className="mt-1.5 flex flex-wrap items-center gap-x-2 gap-y-1 pl-8 text-[12px] text-ink-3">
      {items.map((item, i) => (
        <span key={item} className="flex items-center gap-2">
          {i > 0 && <span className="text-ink-4" aria-hidden>·</span>}
          {item}
        </span>
      ))}
      {problem.topics.map((topic) => (
        <span key={topic} className="rounded-full px-1.5 text-[11.5px] text-ink-3 shadow-[inset_0_0_0_1px_var(--rule-strong)]">
          {topic.replace(/-/g, " ")}
        </span>
      ))}
    </p>
  );
}

/** What a right answer earned, in a few words, from the record after it. */
function earned(record?: ProblemRecord): string | null {
  if (!record) return null;
  if (record.outcome === "solution") return " The solution was open first, so this earns no credit.";
  if (record.outcome === "answer") return " After the answer, so a quarter of the credit.";
  if (record.outcome === "hint") return " With the hint, so three quarters of the credit.";
  return null;
}

/**
 * Choices to pick from, or a box for a number, and a Check button. The
 * verdict stays until the reader changes their answer. Once the answer is
 * open, the correct choices in `correctLetters` are marked.
 *
 * A `served` card asks the server whether the answer is right, since the
 * page doesn't have the key, and the server records the check for a
 * student. A teacher's card checks on the page.
 */
function Checker({
  problem,
  problemRef,
  served,
  correctLetters,
  record,
  onAnswered,
}: {
  problem: Problem;
  problemRef: ProblemRef | null;
  served: boolean;
  correctLetters: string[];
  record?: ProblemRecord;
  onAnswered: (record: ProblemRecord | null, correct: boolean) => void;
}) {
  const ledger = useContext(LedgerContext);
  const name = useId();
  const multi = problem.type === "msq";
  const [picked, setPicked] = useState<string[]>([]);
  const [typed, setTyped] = useState("");
  const [verdict, setVerdict] = useState<boolean | null>(null);
  const [busy, setBusy] = useState(false);
  const [failure, setFailure] = useState<string | null>(null);

  // The last answer the student checked comes back with their record.
  const last = record?.last_answer ?? null;
  const [restored, setRestored] = useState(false);
  useEffect(() => {
    if (restored || last === null) return;
    setRestored(true);
    if (problem.type === "nat") setTyped(typeof last === "string" ? last : "");
    else setPicked(Array.isArray(last) ? last : last ? [last] : []);
    setVerdict(record?.last_correct ?? null);
  }, [last, problem.type, record?.last_correct, restored]);

  const answer: string | string[] = problem.type === "nat" ? typed : multi ? picked : (picked[0] ?? "");
  const empty = problem.type === "nat" ? !typed.trim() : picked.length === 0;
  const unreadable = problem.type === "nat" && !!typed.trim() && parseNumber(typed) === null;

  async function check() {
    if (empty || unreadable || busy) return;
    setFailure(null);
    if (!served) {
      setVerdict(isCorrect(problem, answer));
      return;
    }
    if (!ledger.slug || !problemRef) return;
    setBusy(true);
    try {
      const result = await solutionsApi.check(ledger.slug, problemRef, answer);
      setRestored(true);
      setVerdict(result.correct);
      onAnswered(result.record, result.correct);
    } catch (caught) {
      setFailure(failureText(caught));
    } finally {
      setBusy(false);
    }
  }

  function pick(letter: string) {
    setVerdict(null);
    setPicked((current) =>
      multi ? (current.includes(letter) ? current.filter((l) => l !== letter) : [...current, letter]) : [letter],
    );
  }

  const tolerance = problem.tolerance ?? problem.numeric?.tolerance ?? 0;

  return (
    <div className="mt-3 font-sans">
      {problem.type === "nat" ? (
        <label className="flex flex-wrap items-center gap-2 text-[13.5px] text-ink-2">
          <span className="font-medium">Your answer</span>
          <input
            type="text"
            inputMode="decimal"
            autoComplete="off"
            value={typed}
            onChange={(event) => {
              setTyped(event.target.value);
              setVerdict(null);
            }}
            onKeyDown={(event) => {
              if (event.key === "Enter") void check();
            }}
            aria-invalid={unreadable || verdict === false || undefined}
            className="field max-w-44 py-1.5! tabular-nums"
          />
        </label>
      ) : (
        <fieldset>
          <legend className="sr-only">{multi ? "Choose every correct option" : "Choose one option"}</legend>
          <p className="mb-1.5 text-[12.5px] text-ink-3">{multi ? "Choose every option that is correct." : "Choose one."}</p>
          <ul className="space-y-1.5">
            {problem.choices.map((choice, index) => {
              const letter = LETTERS[index];
              const chosen = picked.includes(letter);
              const right = correctLetters.includes(letter);
              return (
                <li key={letter}>
                  <label
                    className={`flex cursor-pointer items-start gap-2.5 rounded-md px-2.5 py-2 text-[0.97rem] transition-colors ${
                      right
                        ? "bg-[color-mix(in_oklab,var(--good)_9%,transparent)] shadow-[inset_0_0_0_1px_color-mix(in_oklab,var(--good)_45%,transparent)]"
                        : chosen
                          ? "bg-[color-mix(in_oklab,var(--ink)_5%,transparent)] shadow-[inset_0_0_0_1px_var(--rule-strong)]"
                          : "hover:bg-[color-mix(in_oklab,var(--ink)_4%,transparent)]"
                    }`}
                  >
                    <input
                      type={multi ? "checkbox" : "radio"}
                      name={name}
                      checked={chosen}
                      onChange={() => pick(letter)}
                      className="mt-1 size-4 shrink-0 accent-[var(--tier)]"
                    />
                    <span className="w-4 shrink-0 text-[12.5px] font-semibold leading-6 text-ink-3">{letter}.</span>
                    <span className="min-w-0 flex-1 font-serif text-ink-2">
                      <Markdown variant="inline">{choice}</Markdown>
                    </span>
                    {right && (
                      <span className="shrink-0 text-[12px] font-semibold leading-6 text-good">Correct</span>
                    )}
                  </label>
                </li>
              );
            })}
          </ul>
        </fieldset>
      )}

      <div className="mt-2.5 flex flex-wrap items-center gap-3">
        <button type="button" onClick={() => void check()} disabled={empty || unreadable || busy} className="btn btn-secondary min-h-8!">
          {busy ? "Checking…" : "Check"}
        </button>
        <p aria-live="polite" className="text-[13.5px] font-medium">
          {failure ? (
            <span className="text-bad">{failure}</span>
          ) : unreadable ? (
            <span className="text-warn">Type a number, such as 0.25 or 1/4.</span>
          ) : verdict === true ? (
            <span className="text-good">
              ✓ Right.
              {served && earned(record) && <span className="font-normal text-ink-3">{earned(record)}</span>}
            </span>
          ) : verdict === false ? (
            <span className="text-bad">✗ Not quite. Try again.</span>
          ) : null}
        </p>
      </div>
      {problem.type === "nat" && tolerance > 0 && (
        <p className="mt-1 text-[12px] text-ink-4">An answer within {tolerance} of the value counts as right.</p>
      )}
    </div>
  );
}

/**
 * A box for a written answer, and a Submit button. Every answer submitted
 * is kept for the teacher. A teacher's card keeps nothing.
 */
function Written({
  problemRef,
  served,
  record,
  answerSeen,
  onAnswered,
}: {
  problemRef: ProblemRef | null;
  served: boolean;
  record?: ProblemRecord;
  answerSeen: boolean;
  onAnswered: (record: ProblemRecord | null, correct: boolean) => void;
}) {
  const ledger = useContext(LedgerContext);
  const id = useId();
  const [text, setText] = useState("");
  const [busy, setBusy] = useState(false);
  const [failure, setFailure] = useState<string | null>(null);
  const [note, setNote] = useState<string | null>(null);

  const last = typeof record?.last_answer === "string" ? record.last_answer : null;
  const [restored, setRestored] = useState(false);
  useEffect(() => {
    if (restored || last === null) return;
    setRestored(true);
    setText(last);
  }, [last, restored]);

  async function submit() {
    if (!text.trim() || busy) return;
    setFailure(null);
    if (!served || !ledger.recorded) {
      setNote("Your answer isn't kept here.");
      return;
    }
    if (!ledger.slug || !problemRef) return;
    setBusy(true);
    try {
      const result = await solutionsApi.attempt(ledger.slug, problemRef, text);
      setRestored(true);
      onAnswered(result.record, false);
      setNote(null);
    } catch (caught) {
      setFailure(failureText(caught));
    } finally {
      setBusy(false);
    }
  }

  const tries = record?.tries ?? 0;
  let status: string | null = note;
  if (!status && record) {
    if (record.self_mark === "right") status = "You marked this right.";
    else if (record.self_mark === "wrong") status = "You marked this wrong. The solution is open to you.";
    else if (answerSeen) status = "Compare your answer with the answer, then mark yourself.";
    else if (tries > 0) status = `Submitted ${tries === 1 ? "once" : `${tries} times`}.`;
  }

  return (
    <div className="mt-3 font-sans">
      <label htmlFor={id} className="mb-1 block text-[13.5px] font-medium text-ink-2">
        Your answer
      </label>
      <textarea
        id={id}
        value={text}
        rows={3}
        maxLength={20_000}
        onChange={(event) => setText(event.target.value)}
        placeholder="Your working, or just the result"
        className="field min-h-20 w-full resize-y py-1.5! text-[14px] leading-snug"
      />
      <div className="mt-2 flex flex-wrap items-center gap-3">
        <button type="button" onClick={() => void submit()} disabled={!text.trim() || busy} className="btn btn-secondary min-h-8!">
          {busy ? "Submitting…" : "Submit"}
        </button>
        <p aria-live="polite" className="text-[13px] text-ink-3">
          {failure ? <span className="text-bad">{failure}</span> : status}
        </p>
      </div>
    </div>
  );
}

/** "I got it right" or "I got it wrong", once the student has the answer beside their own. */
function SelfMark({
  problemRef,
  onAnswered,
}: {
  problemRef: ProblemRef | null;
  onAnswered: (record: ProblemRecord | null, correct: boolean) => void;
}) {
  const ledger = useContext(LedgerContext);
  const [busy, setBusy] = useState(false);
  const [failure, setFailure] = useState<string | null>(null);

  async function mark(right: boolean) {
    if (!ledger.slug || !problemRef) return;
    setBusy(true);
    setFailure(null);
    try {
      const result = await solutionsApi.mark(ledger.slug, problemRef, right);
      onAnswered(result.record, right);
    } catch (caught) {
      setFailure(failureText(caught));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="mt-3 ml-8 flex flex-wrap items-center gap-2 font-sans">
      <span className="text-[13px] text-ink-2">Did you get it right?</span>
      <button
        type="button"
        onClick={() => void mark(true)}
        disabled={busy}
        className="btn btn-ghost min-h-8! px-2.5! text-good! shadow-[inset_0_0_0_1px_color-mix(in_oklab,var(--good)_45%,transparent)]"
      >
        I got it right
      </button>
      <button
        type="button"
        onClick={() => void mark(false)}
        disabled={busy}
        className="btn btn-ghost min-h-8! px-2.5! text-bad! shadow-[inset_0_0_0_1px_color-mix(in_oklab,var(--bad)_45%,transparent)]"
      >
        I got it wrong
      </button>
      {failure && (
        <span role="alert" className="text-[12.5px] text-bad">
          {failure}
        </span>
      )}
    </div>
  );
}

function Reveal({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div className="fade-in mt-3 ml-8 border-t border-rule pt-3 text-[0.97rem] leading-relaxed text-ink-2">
      <p className="mb-1 font-sans text-[12px] font-semibold text-ink-3">{label}</p>
      {children}
    </div>
  );
}
