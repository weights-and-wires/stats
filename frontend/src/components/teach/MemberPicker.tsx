/**
 * Picks students by ticking them. With a handful of students a list of
 * checkboxes beats a search-as-you-type combobox: every name is visible, and a
 * finger can hit any of them. A filter appears only once the list is long.
 */

import { useState } from "react";

type Candidate = { id: number; name: string; username: string; classes?: { id: number; name: string }[] };

export default function MemberPicker({
  students,
  selected,
  onChange,
  disabled = false,
  label = "Students",
}: {
  students: Candidate[];
  selected: number[];
  onChange: (ids: number[]) => void;
  disabled?: boolean;
  label?: string;
}) {
  const [query, setQuery] = useState("");
  const term = query.trim().toLowerCase();
  const shown = term
    ? students.filter(
        (student) => student.name.toLowerCase().includes(term) || student.username.toLowerCase().includes(term),
      )
    : students;
  const chosen = new Set(selected);

  function toggle(id: number) {
    const next = new Set(chosen);
    if (next.has(id)) next.delete(id);
    else next.add(id);
    onChange(students.map((student) => student.id).filter((entry) => next.has(entry)));
  }

  return (
    <fieldset disabled={disabled} className="min-w-0">
      <legend className="sr-only">{label}</legend>
      <div className="flex flex-wrap items-center gap-2">
        {students.length > 8 && (
          <input
            type="search"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Find a student"
            aria-label="Find a student"
            className="field min-w-0 flex-1 py-1.5! sm:max-w-64"
          />
        )}
        <span className="text-[12.5px] tabular-nums text-ink-3">
          {selected.length} of {students.length} selected
        </span>
        <span className="flex-1" />
        <button
          type="button"
          className="btn btn-ghost min-h-7! px-2! text-[12.5px]!"
          onClick={() => onChange(students.map((student) => student.id))}
        >
          Select all
        </button>
        <button type="button" className="btn btn-ghost min-h-7! px-2! text-[12.5px]!" onClick={() => onChange([])}>
          Clear
        </button>
      </div>
      <ul className="mt-2 max-h-72 overflow-y-auto overscroll-contain rounded-lg border border-rule bg-raise">
        {shown.map((student) => (
          <li key={student.id} className="border-b border-rule last:border-b-0">
            <label className="flex min-h-11 cursor-pointer items-center gap-3 px-3 py-2 text-[14px] leading-snug">
              <input
                type="checkbox"
                checked={chosen.has(student.id)}
                onChange={() => toggle(student.id)}
                className="size-4 accent-[var(--accent)]"
              />
              <span className="min-w-0 flex-1">
                <span className="block font-medium text-ink">{student.name || student.username}</span>
                <span className="block truncate text-[12px] text-ink-3">
                  {[student.username, ...(student.classes ?? []).map((entry) => entry.name)].join(" · ")}
                </span>
              </span>
            </label>
          </li>
        ))}
        {shown.length === 0 && <li className="px-3 py-4 text-center text-[13px] text-ink-3">No student matches.</li>}
      </ul>
    </fieldset>
  );
}
