import { Fragment, useEffect, useId, useMemo, useState, type ReactNode } from "react";

import Markdown from "./Markdown";
import { useAuth } from "../lib/auth";
import type { Difficulty, Problem, ProblemKind, ProblemRef, ProblemType, Tier } from "../lib/api";

const LETTERS = "ABCDEFGHIJ";

/** How many pool problems show at first, and how many more each "Solve more" adds. */
export const PRACTICE_STEP = 5;

type Part = "hint" | "answer" | "solution";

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
 * A right answer checked after the answer or the working was open counts as
 * attempted, not solved, and that mark lasts between visits too.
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

/** Whether a problem can be checked on the page: a choice problem with its letters, or a number. */
export function checkable(problem: Problem): boolean {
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
   The problem sets.
   ------------------------------------------------------------------------ */

type Props = {
  problems: { classwork: Problem[]; homework: Problem[]; practice?: Problem[] };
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
   * reader opened the answer or the working before checking.
   */
  onCheck?: (ref: ProblemRef, correct: boolean, revealed: boolean) => void;
  /** Keeps checked answers in local storage under this scope, such as the chapter's slug. */
  storage?: string;
  /** A line at the top of the homework, such as when it's due. */
  homeworkNote?: ReactNode;
};

/**
 * The problems at the end of a tier: classwork, homework, then the practice
 * pool.
 *
 * Classwork is solved in full, the way a teacher works it at the board, so
 * each problem opens straight onto its answer and working. Homework and
 * practice are the reader's to attempt first, so the hint, the answer, and
 * the working open one at a time. A choice problem or a numerical problem
 * checks the reader's answer on the page.
 *
 * The pool shows `practiceVisible` problems at first, five unless a lesson
 * says otherwise, and "Solve more" adds five at a time. The reader can
 * narrow it by type and difficulty.
 */
export default function Problems({
  problems,
  tier,
  refs,
  footer,
  practiceVisible = PRACTICE_STEP,
  practiceMore = true,
  onCheck,
  storage,
  homeworkNote,
}: Props) {
  const refOf = (kind: ProblemKind, index: number): ProblemRef | null =>
    refs?.[kind]?.[index] ?? (tier ? `${tier}:${kind}:${index}` : null);

  // Saved answers belong to the reader, so a change of reader reloads them.
  const { user } = useAuth();
  const bucket = storageBucket(user?.id);
  const common = { refOf, onCheck, storage: storage ? `${bucket}/${storage}` : undefined };
  return (
    <Fragment key={bucket}>
      <ProblemSet
        kind="classwork"
        title="Classwork"
        lead="Worked in full. Try each one on paper before you open the solution."
        problems={problems.classwork}
        parts={["solution"]}
        footer={footer}
        {...common}
      />
      <ProblemSet
        kind="homework"
        title="Homework"
        lead="Attempt each one on paper first. Check your answer, and read the working only if you need it."
        problems={problems.homework}
        parts={["hint", "answer", "solution"]}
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
  parts,
  refOf,
  onCheck,
  storage,
  footer,
  note,
}: Common & { kind: ProblemKind; title: string; lead: string; problems: Problem[]; parts: Part[]; note?: ReactNode }) {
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
              parts={parts}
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
                parts={["hint", "answer", "solution"]}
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

function ProblemCard({
  n,
  problem,
  parts,
  tags = false,
  footer,
  storageKey,
  onCheck,
}: {
  n: number;
  problem: Problem;
  parts: Part[];
  tags?: boolean;
  footer?: ReactNode;
  storageKey?: string;
  onCheck?: (correct: boolean, revealed: boolean) => void;
}) {
  const [open, setOpen] = useState<Set<Part>>(new Set());
  // Whether the answer or the working has been open at any point, even if the
  // reader has closed it since.
  const [peeked, setPeeked] = useState(() => (storageKey ? wasRevealed(storageKey) : false));
  const offered = parts.filter((part) => part !== "hint" || problem.hint);
  const canCheck = checkable(problem);

  function toggle(part: Part) {
    if (part !== "hint" && !open.has(part) && !peeked) {
      setPeeked(true);
      if (storageKey) saveRevealed(storageKey);
    }
    setOpen((current) => {
      const next = new Set(current);
      if (next.has(part)) next.delete(part);
      else next.add(part);
      return next;
    });
  }

  // Classwork's one control opens the answer and the working together.
  const showAnswer = open.has("answer") || (!parts.includes("answer") && open.has("solution"));

  return (
    <li className={`card px-4 py-4 sm:px-5 ${open.size > 0 ? "is-open" : ""}`}>
      <div className="flex items-baseline gap-3">
        <span className="w-5 shrink-0 text-[12.5px] tabular-nums text-ink-4">{n}</span>
        <h3 className="min-w-0 flex-1 font-serif text-[1.08rem] font-semibold leading-snug text-ink">
          <Markdown variant="inline">{problem.title}</Markdown>
        </h3>
      </div>
      {tags && <Tags problem={problem} />}

      <div className="mt-2 pl-8 text-[0.98rem] leading-relaxed text-ink-2">
        <Markdown variant="plain">{problem.problem}</Markdown>
        {canCheck ? (
          <Checker problem={problem} revealed={showAnswer} peeked={peeked} storageKey={storageKey} onCheck={onCheck} />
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

      <div className="mt-3 flex flex-wrap gap-2 pl-8">
        {offered.map((part) => (
          <button
            key={part}
            type="button"
            onClick={() => toggle(part)}
            aria-expanded={open.has(part)}
            className="btn btn-ghost min-h-8! px-2.5! shadow-[inset_0_0_0_1px_var(--rule-strong)]"
          >
            {open.has(part) ? "Hide" : "Show"} {part}
          </button>
        ))}
      </div>

      {open.has("hint") && problem.hint && (
        <Reveal label="Hint">
          <Markdown variant="plain">{problem.hint}</Markdown>
        </Reveal>
      )}
      {showAnswer && (
        <Reveal label="Answer">
          <Markdown variant="plain">{problem.answer}</Markdown>
        </Reveal>
      )}
      {open.has("solution") && (
        <Reveal label="Solution">
          <Markdown variant="plain">{problem.solution}</Markdown>
        </Reveal>
      )}
      {footer && <div className="mt-3 border-t border-rule pt-3 sm:pl-8">{footer}</div>}
    </li>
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
 * open, the correct choices are marked. `peeked` says the answer or the
 * working has been open, so a right answer counts as attempted, not solved.
 */
function Checker({
  problem,
  revealed,
  peeked,
  storageKey,
  onCheck,
}: {
  problem: Problem;
  revealed: boolean;
  peeked: boolean;
  storageKey?: string;
  onCheck?: (correct: boolean, revealed: boolean) => void;
}) {
  const name = useId();
  const [saved] = useState<Attempt | undefined>(() => (storageKey ? readAttempt(storageKey) : undefined));
  const multi = problem.type === "msq";
  const [picked, setPicked] = useState<string[]>(() =>
    saved && Array.isArray(saved.answer) ? saved.answer : saved && problem.type !== "nat" ? [String(saved.answer)] : [],
  );
  const [typed, setTyped] = useState<string>(() => (saved && typeof saved.answer === "string" && problem.type === "nat" ? saved.answer : ""));
  const [verdict, setVerdict] = useState<boolean | null>(saved ? saved.correct : null);
  // Whether the last check came after the answer or the working was open.
  const [shownFirst, setShownFirst] = useState(false);

  const answer: string | string[] = problem.type === "nat" ? typed : multi ? picked : (picked[0] ?? "");
  const empty = problem.type === "nat" ? !typed.trim() : picked.length === 0;
  const unreadable = problem.type === "nat" && !!typed.trim() && parseNumber(typed) === null;

  function check() {
    if (empty || unreadable) return;
    const correct = isCorrect(problem, answer);
    setVerdict(correct);
    setShownFirst(peeked);
    if (storageKey) saveAttempt(storageKey, { answer, correct });
    onCheck?.(correct, peeked);
  }

  function pick(letter: string) {
    setVerdict(null);
    setPicked((current) =>
      multi ? (current.includes(letter) ? current.filter((l) => l !== letter) : [...current, letter]) : [letter],
    );
  }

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
              if (event.key === "Enter") check();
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
              const right = revealed && problem.correct.includes(letter);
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
        <button type="button" onClick={check} disabled={empty || unreadable} className="btn btn-secondary min-h-8!">
          Check
        </button>
        <p aria-live="polite" className="text-[13.5px] font-medium">
          {unreadable ? (
            <span className="text-warn">Type a number, such as 0.25 or 1/4.</span>
          ) : verdict === true ? (
            <span className="text-good">
              ✓ Right.
              {shownFirst && onCheck && <span className="font-normal text-ink-3"> The answer was shown first, so this counts as attempted.</span>}
            </span>
          ) : verdict === false ? (
            <span className="text-bad">✗ Not quite. Try again, or open the {problem.hint ? "hint" : "answer"}.</span>
          ) : null}
        </p>
      </div>
      {problem.type === "nat" && problem.numeric && problem.numeric.tolerance > 0 && (
        <p className="mt-1 text-[12px] text-ink-4">An answer within {problem.numeric.tolerance} of the value counts as right.</p>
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
