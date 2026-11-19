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

/** What a reader answered and whether it was right, as kept between visits. */
export type Attempt = { answer: string | string[]; correct: boolean };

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
   Attempts in local storage.
   ------------------------------------------------------------------------ */

/*
 * Each reader's attempts, and the problems whose answer or working they
 * opened, live under their own storage key: `u{id}` for a signed-in reader
 * and `anon` for a reader who isn't signed in, so a second account on the
 * same browser never sees the first one's answers. A problem's storage key
 * is `{bucket}/{scope}|{ref}`, such as `u7/lesson-1|school:homework:0`.
 *
 * A signed-in student's record lives on the server instead, and the server
 * decides what counts. For a reader who isn't signed in, a checked answer or
 * an opened answer or working is what opens the rest of the problem on a
 * later visit.
 */
const ATTEMPTS_PREFIX = "stats.attempts.v2.";
const REVEALED_PREFIX = "stats.revealed.v2.";
const LEGACY_ATTEMPTS = "stats.attempts.v1";
const LEGACY_REVEALED = "stats.revealed.v1";

/** The storage bucket for a reader: their user id, or `anon` when signed out. */
export function storageBucket(userId: number | null | undefined): string {
  return userId ? `u${userId}` : "anon";
}

function splitKey(key: string): { bucket: string; item: string } {
  const at = key.indexOf("/");
  return at < 0 ? { bucket: "anon", item: key } : { bucket: key.slice(0, at), item: key.slice(at + 1) };
}

function readJson(name: string): unknown {
  try {
    const raw = window.localStorage.getItem(name);
    return raw ? (JSON.parse(raw) as unknown) : null;
  } catch {
    return null;
  }
}

/**
 * The old attempts weren't kept per reader. Those from the open book move to
 * the signed-out bucket, once. Those from a lesson belonged to whoever was
 * signed in at the time, so they're dropped rather than shown to anyone.
 */
function migrateLegacy() {
  try {
    const attempts = readJson(LEGACY_ATTEMPTS);
    const revealed = readJson(LEGACY_REVEALED);
    if (attempts === null && revealed === null) return;
    const book = (key: string) => !key.startsWith("lesson-");
    if (attempts && typeof attempts === "object" && !window.localStorage.getItem(`${ATTEMPTS_PREFIX}anon`)) {
      const kept = Object.fromEntries(Object.entries(attempts as Record<string, Attempt>).filter(([key]) => book(key)));
      window.localStorage.setItem(`${ATTEMPTS_PREFIX}anon`, JSON.stringify(kept));
    }
    if (Array.isArray(revealed) && !window.localStorage.getItem(`${REVEALED_PREFIX}anon`)) {
      const kept = revealed.filter((key): key is string => typeof key === "string" && book(key));
      window.localStorage.setItem(`${REVEALED_PREFIX}anon`, JSON.stringify(kept));
    }
    window.localStorage.removeItem(LEGACY_ATTEMPTS);
    window.localStorage.removeItem(LEGACY_REVEALED);
  } catch {
    // Without storage there's nothing to move.
  }
}

let migrated = false;

function bucketAttempts(bucket: string): Record<string, Attempt> {
  if (!migrated) {
    migrated = true;
    migrateLegacy();
  }
  const parsed = readJson(`${ATTEMPTS_PREFIX}${bucket}`);
  return parsed && typeof parsed === "object" && !Array.isArray(parsed) ? (parsed as Record<string, Attempt>) : {};
}

function bucketRevealed(bucket: string): string[] {
  if (!migrated) {
    migrated = true;
    migrateLegacy();
  }
  const parsed = readJson(`${REVEALED_PREFIX}${bucket}`);
  return Array.isArray(parsed) ? parsed.filter((key): key is string => typeof key === "string") : [];
}

function readAttempt(key: string): Attempt | undefined {
  const { bucket, item } = splitKey(key);
  return bucketAttempts(bucket)[item];
}

function saveAttempt(key: string, attempt: Attempt) {
  const { bucket, item } = splitKey(key);
  try {
    const all = bucketAttempts(bucket);
    all[item] = attempt;
    window.localStorage.setItem(`${ATTEMPTS_PREFIX}${bucket}`, JSON.stringify(all));
  } catch {
    // Without storage, an attempt lasts as long as the page.
  }
}

function wasRevealed(key: string): boolean {
  const { bucket, item } = splitKey(key);
  return bucketRevealed(bucket).includes(item);
}

function saveRevealed(key: string) {
  const { bucket, item } = splitKey(key);
  try {
    const all = bucketRevealed(bucket);
    if (!all.includes(item)) window.localStorage.setItem(`${REVEALED_PREFIX}${bucket}`, JSON.stringify([...all, item]));
  } catch {
    // Without storage, the mark lasts as long as the page.
  }
}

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
   The record: what a signed-in student has opened and solved.
   ------------------------------------------------------------------------ */

/** How long the hint has to be open before the answer and the solution open. The server's `WAIT_SECONDS`. */
const WAIT_MS = 60_000;

const CREDIT: Record<ProblemOutcome, number> = { own: 1, hint: 0.5, viewed: 0, tried: 0 };

/**
 * What every card needs to know about the reader. `served` means the parts
 * come from the server one at a time rather than with the chapter, which is
 * everyone but a teacher. `recorded` means the server keeps a record, which
 * is a signed-in student.
 */
type Ledger = {
  slug?: string;
  served: boolean;
  recorded: boolean;
  records: Record<ProblemRef, ProblemRecord>;
  save: (record: ProblemRecord) => void;
};

const LedgerContext = createContext<Ledger>({ served: false, recorded: false, records: {}, save: () => undefined });

export function tallyOf(records: Iterable<ProblemRecord>): ProblemTally {
  const tally: ProblemTally = { own: 0, hint: 0, viewed: 0, tried: 0, touched: 0, credit: 0 };
  for (const record of records) {
    if (!record.outcome) continue;
    tally[record.outcome] += 1;
    tally.touched += 1;
    tally.credit += CREDIT[record.outcome];
  }
  return tally;
}

/** The time, ticking once a second until `until` has passed. */
function useNow(until: number | null): number {
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    if (until === null) return;
    if (until <= Date.now()) {
      setNow(Date.now());
      return;
    }
    const timer = window.setInterval(() => {
      const at = Date.now();
      setNow(at);
      if (at >= until) window.clearInterval(timer);
    }, 1000);
    return () => window.clearInterval(timer);
  }, [until]);
  return now;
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
   * Called each time a reader checks an answer. `revealed` says whether the
   * answer or the solution was open before the problem was solved, so a right
   * answer earns nothing.
   */
  onCheck?: (ref: ProblemRef, correct: boolean, revealed: boolean) => void;
  /** Keeps checked answers in local storage under this scope, such as the chapter's slug. */
  storage?: string;
  /** A line at the top of the homework, such as when it's due. */
  homeworkNote?: ReactNode;
  /** Fetches the student's record again whenever this changes, such as after a lesson mark. */
  reloadOn?: unknown;
};

/**
 * The problems at the end of a tier: classwork, homework, then the practice
 * pool.
 *
 * Every problem is the reader's to attempt first. The hint opens on request.
 * The answer and the solution are a last resort: they stay shut until the
 * reader has had a go, by checking an answer or saying they've worked it on
 * paper, or until the hint has been open a minute, and then each asks "are
 * you sure?" before it opens. For a signed-in student the server serves each
 * part, records it, and scores the problem by what was open before it was
 * solved; the backend's `solutions` module has the rules. A teacher gets every
 * part with the chapter and opens them freely.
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
  storage,
  homeworkNote,
  reloadOn,
}: Props) {
  const refOf = (kind: ProblemKind, index: number): ProblemRef | null =>
    refs?.[kind]?.[index] ?? (tier ? `${tier}:${kind}:${index}` : null);

  // Saved answers belong to the reader, so a change of reader reloads them.
  const { user } = useAuth();
  const bucket = storageBucket(user?.id);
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
  }, [recorded, slug, bucket, reloadOn]);
  const save = useCallback((record: ProblemRecord) => setRecords((current) => ({ ...current, [record.ref]: record })), []);
  const ledger = useMemo<Ledger>(() => ({ slug, served, recorded, records, save }), [slug, served, recorded, records, save]);

  const common = { refOf, onCheck, storage: storage ? `${bucket}/${storage}` : undefined };
  return (
    <LedgerContext.Provider value={ledger}>
      <Fragment key={bucket}>
        {recorded && problems.classwork.length + problems.homework.length + (problems.practice?.length ?? 0) > 0 && (
          <Tally tally={tallyOf(Object.values(records))} />
        )}
        <ProblemSet
          kind="classwork"
          title="Classwork"
          lead="Work each one on paper first. When you've had a go, the answer and the worked solution open."
          problems={problems.classwork}
          footer={footer}
          {...common}
        />
        <ProblemSet
          kind="homework"
          title="Homework"
          lead="Attempt each one on paper first and check your answer. The hint is there when you're stuck; the answer and the working open once you've had a go."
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

/** The student's own count for the chapter, and what each way of solving earns. */
function Tally({ tally }: { tally: ProblemTally }) {
  const credit = Number.isInteger(tally.credit) ? String(tally.credit) : tally.credit.toFixed(1);
  return (
    <section aria-label="Your problems in this chapter" className="mt-14 rounded-lg bg-chrome px-4 py-3 text-[13.5px] shadow-[inset_0_0_0_1px_var(--rule)]">
      {tally.touched > 0 ? (
        <p className="flex flex-wrap items-baseline gap-x-2 gap-y-1 text-ink-2">
          <span className="font-medium text-ink">In this chapter:</span>
          <span>
            Solved on your own <span className="font-semibold tabular-nums text-good">{tally.own}</span>
          </span>
          <span className="text-ink-4" aria-hidden>·</span>
          <span>
            with the hint <span className="font-semibold tabular-nums text-warn">{tally.hint}</span>
          </span>
          <span className="text-ink-4" aria-hidden>·</span>
          <span>
            solution viewed <span className="font-semibold tabular-nums text-bad">{tally.viewed}</span>
          </span>
          {tally.tried > 0 && (
            <>
              <span className="text-ink-4" aria-hidden>·</span>
              <span>
                still open <span className="font-semibold tabular-nums">{tally.tried}</span>
              </span>
            </>
          )}
          <span className="text-ink-4" aria-hidden>·</span>
          <span>
            credit <span className="font-semibold tabular-nums">{credit}</span> of {tally.touched}
          </span>
        </p>
      ) : (
        <p className="text-ink-2">Your record of these problems starts with your first answer.</p>
      )}
      <p className="mt-1 text-[12.5px] text-ink-3">
        A problem solved on your own earns full credit, with the hint half, and none once you've seen its answer or
        solution before solving it. Your teacher sees which ones you opened.
      </p>
    </section>
  );
}

type Common = {
  refOf: (kind: ProblemKind, index: number) => ProblemRef | null;
  onCheck?: (ref: ProblemRef, correct: boolean, revealed: boolean) => void;
  storage?: string;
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
  storage,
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
              storageKey={storage && ref ? `${storage}|${ref}` : undefined}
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
  storage,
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
        {more
          ? `Start with ${Math.min(visible, pool.length)}. When you want more, choose Solve more.`
          : "Work each one on paper, then check your answer."}{" "}
        Choice and numerical problems check your answer here.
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
                storageKey={storage && ref ? `${storage}|${ref}` : undefined}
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
  return caught instanceof ApiError ? caught.message : "That didn't open. Check your connection and try again.";
}

/**
 * One problem, with its hint, answer, and solution behind buttons.
 *
 * A teacher's card has every part already and opens each one at once. Anyone
 * else's card fetches each part when it first opens. The answer and the
 * solution wait for the ladder, and the first time each opens, a dialog asks
 * the reader to keep trying instead. A reader who isn't signed in has no
 * record on the server, so for them the ladder runs on what this browser saw.
 */
function ProblemCard({
  n,
  problem,
  problemRef,
  tags = false,
  footer,
  storageKey,
  onCheck,
}: {
  n: number;
  problem: Problem;
  problemRef: ProblemRef | null;
  tags?: boolean;
  footer?: ReactNode;
  storageKey?: string;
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
  const [busy, setBusy] = useState<Part | "attempt" | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [local, setLocal] = useState(() => ({
    tried: storageKey ? readAttempt(storageKey) !== undefined : false,
    peeked: storageKey ? wasRevealed(storageKey) : false,
    hintAt: null as number | null,
  }));

  // When the answer and the solution open, in milliseconds, or null until the reader has a go.
  let opensAt: number | null;
  if (inline) opensAt = 0;
  else if (ledger.recorded) opensAt = record?.unlocks_at ? Date.parse(record.unlocks_at) : null;
  else opensAt = local.tried || local.peeked ? 0 : local.hintAt !== null ? local.hintAt + WAIT_MS : null;
  const now = useNow(opensAt);
  const unlocked = inline || !!record?.unlocked || (opensAt !== null && now >= opensAt);
  const tried = ledger.recorded ? !!record?.tried_at : local.tried;

  function seen(part: Part): boolean {
    if (texts[part] !== undefined) return true;
    if (part === "hint") return false;
    return ledger.recorded ? !!record?.revealed[part] : local.peeked;
  }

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
    else if (part !== "hint" && !seen(part)) setAsking(part);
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
      if (!ledger.recorded) {
        if (part === "hint") setLocal((current) => ({ ...current, hintAt: current.hintAt ?? Date.now() }));
        else {
          setLocal((current) => ({ ...current, peeked: true }));
          if (storageKey) saveRevealed(storageKey);
        }
      }
      setOpen((current) => new Set(current).add(part));
    } catch (caught) {
      setError(failureText(caught));
    } finally {
      setBusy(null);
      setAsking(null);
    }
  }

  /** A paper problem: the reader says they've had a go, or with `solved`, that they solved it. */
  async function attempt(solved: boolean) {
    setError(null);
    if (!ledger.recorded) {
      setLocal((current) => ({ ...current, tried: true }));
      if (storageKey) saveAttempt(storageKey, { answer: "", correct: false });
      return;
    }
    if (!ledger.slug || !problemRef) return;
    setBusy("attempt");
    try {
      const result = await solutionsApi.attempt(ledger.slug, problemRef, solved);
      if (result.record) ledger.save(result.record);
    } catch (caught) {
      setError(failureText(caught));
    } finally {
      setBusy(null);
    }
  }

  const offered = PARTS.filter((part) => part !== "hint" || hasHint);
  const locked = (part: Part) => part !== "hint" && !unlocked && !seen(part);
  const waiting = !unlocked && opensAt !== null ? Math.max(1, Math.ceil((opensAt - now) / 1000)) : null;

  return (
    <li className={`card px-4 py-4 sm:px-5 ${open.size > 0 ? "is-open" : ""}`}>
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
            storageKey={storageKey}
            onChecked={() => {
              if (!ledger.recorded) setLocal((current) => ({ ...current, tried: true }));
            }}
            onCheck={onCheck}
          />
        ) : (
          problem.choices.length > 0 && (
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
          )
        )}
      </div>

      <div className="mt-3 flex flex-wrap items-center gap-2 pl-8">
        {!inline && paper && !tried && (
          <button
            type="button"
            onClick={() => void attempt(false)}
            disabled={busy !== null}
            className="btn btn-secondary min-h-8! px-2.5!"
          >
            I've had a go
          </button>
        )}
        {offered.map((part) => (
          <button
            key={part}
            type="button"
            onClick={() => toggle(part)}
            disabled={locked(part) || busy !== null}
            aria-expanded={open.has(part)}
            aria-describedby={locked(part) ? reasonId : undefined}
            className="btn btn-ghost min-h-8! px-2.5! shadow-[inset_0_0_0_1px_var(--rule-strong)] disabled:opacity-55"
          >
            {busy === part ? "Opening…" : `${open.has(part) ? "Hide" : "Show"} ${PART_LABEL[part]}`}
          </button>
        ))}
        {ledger.recorded && paper && tried && !record?.solved_at && (
          <button
            type="button"
            onClick={() => void attempt(true)}
            disabled={busy !== null}
            className="btn btn-ghost min-h-8! px-2.5! text-good! shadow-[inset_0_0_0_1px_color-mix(in_oklab,var(--good)_45%,transparent)]"
          >
            I got it right
          </button>
        )}
      </div>
      {!inline && !unlocked && offered.some(locked) && (
        <p id={reasonId} className="mt-2 pl-8 text-[12.5px] text-ink-3" aria-live="polite">
          {waiting !== null
            ? `The answer and the solution open in ${waiting} s.`
            : `The answer and the solution open once you've ${paper ? "had a go" : "checked an answer"}${
                hasHint ? ", or a minute after you open the hint" : ""
              }.`}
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
          {paper && asking === "answer" ? (
            <p className="text-ink-3">Compare it with your own working, then say whether you got it right.</p>
          ) : (
            !record?.solved_at && (
              <p className="text-ink-3">
                {ledger.recorded
                  ? "Once you've seen it, solving this problem earns no credit."
                  : "Working it out yourself is what makes it stick."}
              </p>
            )
          )}
        </RevealDialog>
      )}
    </li>
  );
}

/** How the problem counts for the student, from the server's record. */
function OutcomeMark({ record }: { record: ProblemRecord }) {
  const opened = record.revealed.solution ? "Solution viewed" : record.revealed.answer ? "Answer viewed" : null;
  const [label, tone] =
    record.outcome === "viewed"
      ? [opened ?? "Solution viewed", "text-bad shadow-[inset_0_0_0_1px_color-mix(in_oklab,var(--bad)_45%,transparent)]"]
      : record.outcome === "own"
        ? ["Solved on your own", "text-good shadow-[inset_0_0_0_1px_color-mix(in_oklab,var(--good)_45%,transparent)]"]
        : record.outcome === "hint"
          ? ["Solved with the hint", "text-warn shadow-[inset_0_0_0_1px_color-mix(in_oklab,var(--warn)_45%,transparent)]"]
          : opened
            ? [opened, "text-ink-3 shadow-[inset_0_0_0_1px_var(--rule-strong)]"]
            : [null, ""];
  if (!label) return null;
  return (
    <span className={`shrink-0 self-start rounded-full px-2 py-0.5 font-sans text-[11.5px] font-medium ${tone}`}>
      {label}
      {record.outcome !== "viewed" && record.solved_at && record.revealed.solution && (
        <span className="font-normal text-ink-4"> · solution read after</span>
      )}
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
  storageKey,
  onChecked,
  onCheck,
}: {
  problem: Problem;
  problemRef: ProblemRef | null;
  served: boolean;
  correctLetters: string[];
  record?: ProblemRecord;
  storageKey?: string;
  onChecked: () => void;
  onCheck?: (correct: boolean, revealed: boolean) => void;
}) {
  const ledger = useContext(LedgerContext);
  const name = useId();
  const [saved] = useState<Attempt | undefined>(() => (storageKey ? readAttempt(storageKey) : undefined));
  const multi = problem.type === "msq";
  const [picked, setPicked] = useState<string[]>(() =>
    saved && Array.isArray(saved.answer) ? saved.answer : saved && problem.type !== "nat" && saved.answer ? [String(saved.answer)] : [],
  );
  const [typed, setTyped] = useState<string>(() => (saved && typeof saved.answer === "string" && problem.type === "nat" ? saved.answer : ""));
  const [verdict, setVerdict] = useState<boolean | null>(saved ? saved.correct : null);
  const [busy, setBusy] = useState(false);
  const [failure, setFailure] = useState<string | null>(null);

  const answer: string | string[] = problem.type === "nat" ? typed : multi ? picked : (picked[0] ?? "");
  const empty = problem.type === "nat" ? !typed.trim() : picked.length === 0;
  const unreadable = problem.type === "nat" && !!typed.trim() && parseNumber(typed) === null;

  async function check() {
    if (empty || unreadable || busy) return;
    setFailure(null);
    let correct: boolean;
    let gaveAway = false;
    if (served) {
      if (!ledger.slug || !problemRef) return;
      setBusy(true);
      try {
        const result = await solutionsApi.check(ledger.slug, problemRef, answer);
        correct = result.correct;
        if (result.record) {
          ledger.save(result.record);
          gaveAway = result.record.outcome === "viewed";
        }
      } catch (caught) {
        setFailure(failureText(caught));
        return;
      } finally {
        setBusy(false);
      }
    } else {
      correct = isCorrect(problem, answer);
    }
    setVerdict(correct);
    if (storageKey) saveAttempt(storageKey, { answer, correct });
    onChecked();
    onCheck?.(correct, gaveAway);
  }

  function pick(letter: string) {
    setVerdict(null);
    setPicked((current) =>
      multi ? (current.includes(letter) ? current.filter((l) => l !== letter) : [...current, letter]) : [letter],
    );
  }

  const tolerance = problem.tolerance ?? problem.numeric?.tolerance ?? 0;
  const opened = record?.revealed.solution ? "solution" : "answer";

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
              {record?.outcome === "viewed" && (
                <span className="font-normal text-ink-3"> The {opened} was open first, so this earns no credit.</span>
              )}
              {record?.outcome === "hint" && <span className="font-normal text-ink-3"> With the hint, so half credit.</span>}
            </span>
          ) : verdict === false ? (
            <span className="text-bad">✗ Not quite. Try again{problem.has_hint ?? problem.hint ? ", or open the hint" : ""}.</span>
          ) : null}
        </p>
      </div>
      {problem.type === "nat" && tolerance > 0 && (
        <p className="mt-1 text-[12px] text-ink-4">An answer within {tolerance} of the value counts as right.</p>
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
