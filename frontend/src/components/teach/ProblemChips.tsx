/**
 * A problem's type, difficulty, and style as small chips, and the filter bar
 * a teacher narrows a long pool with. The lesson editor and the teaching book
 * both use them.
 */

import { DIFFICULTY_LABEL, STYLE_LABEL, TYPE_LABEL } from "../Problems";
import type { Difficulty, Problem, ProblemType } from "../../lib/api";

const TYPES: ProblemType[] = ["mcq", "msq", "nat", "short", "proof"];
const DIFFICULTIES: Difficulty[] = [1, 2, 3];

const SHORT_TYPE: Record<ProblemType, string> = {
  mcq: "MCQ",
  msq: "MSQ",
  nat: "Numerical",
  short: "Short",
  proof: "Proof",
};

const DIFFICULTY_COLOUR: Record<Difficulty, string> = {
  1: "var(--good)",
  2: "var(--accent)",
  3: "var(--bad)",
};

function Chip({ children, colour, title }: { children: React.ReactNode; colour?: string; title?: string }) {
  return (
    <span
      title={title}
      className="inline-flex h-[18px] shrink-0 items-center gap-1 rounded-full px-1.5 text-[10.5px] font-medium leading-none"
      style={{
        color: colour ?? "var(--ink-3)",
        background: colour ? `color-mix(in oklab, ${colour} 9%, transparent)` : "var(--sunk)",
        boxShadow: `inset 0 0 0 1px ${colour ? `color-mix(in oklab, ${colour} 28%, transparent)` : "var(--rule)"}`,
      }}
    >
      {children}
    </span>
  );
}

/** Three dots, filled up to the difficulty. */
function Dots({ level }: { level: Difficulty }) {
  return (
    <span aria-hidden className="inline-flex gap-[2px]">
      {DIFFICULTIES.map((n) => (
        <span
          key={n}
          className="size-[5px] rounded-full"
          style={{ background: n <= level ? "currentColor" : "color-mix(in oklab, currentColor 25%, transparent)" }}
        />
      ))}
    </span>
  );
}

export function ProblemChips({ problem }: { problem: Problem }) {
  if (!problem.type && !problem.difficulty && !problem.style) return null;
  return (
    <span className="flex flex-wrap items-center gap-1">
      {problem.type && <Chip title={TYPE_LABEL[problem.type]}>{SHORT_TYPE[problem.type]}</Chip>}
      {problem.difficulty && (
        <Chip colour={DIFFICULTY_COLOUR[problem.difficulty]} title={DIFFICULTY_LABEL[problem.difficulty]}>
          <Dots level={problem.difficulty} />
          {DIFFICULTY_LABEL[problem.difficulty]}
        </Chip>
      )}
      {problem.style && <Chip>{STYLE_LABEL[problem.style] ?? problem.style}</Chip>}
    </span>
  );
}

export type ProblemFilter = {
  query: string;
  types: ProblemType[];
  difficulties: Difficulty[];
  styles: string[];
};

export const NO_FILTER: ProblemFilter = { query: "", types: [], difficulties: [], styles: [] };

export function filterActive(filter: ProblemFilter): boolean {
  return !!filter.query.trim() || filter.types.length > 0 || filter.difficulties.length > 0 || filter.styles.length > 0;
}

export function matches(problem: Problem, filter: ProblemFilter): boolean {
  if (filter.types.length && (!problem.type || !filter.types.includes(problem.type))) return false;
  if (filter.difficulties.length && (!problem.difficulty || !filter.difficulties.includes(problem.difficulty))) return false;
  if (filter.styles.length && (!problem.style || !filter.styles.includes(problem.style))) return false;
  const term = filter.query.trim().toLowerCase();
  if (term) {
    const text = [problem.title, problem.problem, ...(problem.topics ?? [])].join(" ").toLowerCase();
    if (!text.includes(term)) return false;
  }
  return true;
}

function toggle<T>(list: T[], value: T): T[] {
  return list.includes(value) ? list.filter((entry) => entry !== value) : [...list, value];
}

function FilterChip({ on, onClick, children }: { on: boolean; onClick: () => void; children: React.ReactNode }) {
  return (
    <button
      type="button"
      aria-pressed={on}
      onClick={onClick}
      className={`min-h-7 rounded-full px-2.5 text-[12px] font-medium transition-colors ${
        on
          ? "bg-[color-mix(in_oklab,var(--accent)_12%,transparent)] text-accent shadow-[inset_0_0_0_1px_color-mix(in_oklab,var(--accent)_45%,transparent)]"
          : "text-ink-3 shadow-[inset_0_0_0_1px_var(--rule-strong)] hover:text-ink"
      }`}
    >
      {children}
    </button>
  );
}

/**
 * Search, then chips for the types, difficulties, and styles the problems
 * actually have. A kind of chip that would offer one choice only is left out.
 */
export function ProblemFilterBar({
  problems,
  filter,
  onChange,
  idPrefix,
}: {
  problems: Problem[];
  filter: ProblemFilter;
  onChange: (next: ProblemFilter) => void;
  idPrefix: string;
}) {
  const types = TYPES.filter((type) => problems.some((p) => p.type === type));
  const difficulties = DIFFICULTIES.filter((d) => problems.some((p) => p.difficulty === d));
  const styles = [...new Set(problems.map((p) => p.style).filter((s): s is string => !!s))].sort();
  return (
    <div className="space-y-2">
      <input
        id={`${idPrefix}-search`}
        type="search"
        value={filter.query}
        onChange={(event) => onChange({ ...filter, query: event.target.value })}
        placeholder="Search problems by title, text, or topic"
        aria-label="Search problems"
        className="field py-1.5! text-[13px]!"
      />
      <div className="flex flex-wrap items-center gap-1.5">
        {types.length > 1 &&
          types.map((type) => (
            <FilterChip key={type} on={filter.types.includes(type)} onClick={() => onChange({ ...filter, types: toggle(filter.types, type) })}>
              {SHORT_TYPE[type]}
            </FilterChip>
          ))}
        {difficulties.length > 1 && <span className="mx-0.5 h-4 w-px bg-rule-strong" aria-hidden />}
        {difficulties.length > 1 &&
          difficulties.map((d) => (
            <FilterChip
              key={d}
              on={filter.difficulties.includes(d)}
              onClick={() => onChange({ ...filter, difficulties: toggle(filter.difficulties, d) })}
            >
              {DIFFICULTY_LABEL[d]}
            </FilterChip>
          ))}
        {styles.length > 1 && <span className="mx-0.5 h-4 w-px bg-rule-strong" aria-hidden />}
        {styles.length > 1 &&
          styles.map((style) => (
            <FilterChip key={style} on={filter.styles.includes(style)} onClick={() => onChange({ ...filter, styles: toggle(filter.styles, style) })}>
              {STYLE_LABEL[style] ?? style}
            </FilterChip>
          ))}
        {filterActive(filter) && (
          <button type="button" className="ml-1 text-[12px] font-medium text-accent hover:underline" onClick={() => onChange(NO_FILTER)}>
            Clear filters
          </button>
        )}
      </div>
    </div>
  );
}
