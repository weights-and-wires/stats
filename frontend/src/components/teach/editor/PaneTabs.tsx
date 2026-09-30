/** The row of panes along the top of the lesson editor's left side. */

export type Pane = "content" | "details" | "slides" | "students";

const PANES: { id: Pane; label: string }[] = [
  { id: "content", label: "Content" },
  { id: "details", label: "Details" },
  { id: "slides", label: "Slides" },
  { id: "students", label: "Students" },
];

export default function PaneTabs({ value, onChange, panes = PANES }: { value: Pane; onChange: (pane: Pane) => void; panes?: { id: Pane; label: string }[] }) {
  return (
    <div role="tablist" aria-label="Edit" className="flex gap-0.5 rounded-lg bg-chrome p-[3px] shadow-[inset_0_0_0_1px_var(--rule)]">
      {panes.map((entry) => (
        <button
          key={entry.id}
          type="button"
          role="tab"
          aria-selected={value === entry.id}
          onClick={() => onChange(entry.id)}
          className={`min-h-8 flex-1 rounded-md px-2 text-[13px] font-medium transition-colors ${
            value === entry.id ? "bg-raise text-ink shadow-[inset_0_0_0_1px_var(--rule-strong)]" : "text-ink-3 hover:text-ink"
          }`}
        >
          {entry.label}
        </button>
      ))}
    </div>
  );
}

