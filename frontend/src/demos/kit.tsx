/**
 * The controls and the plotting frame every demo is built from.
 *
 * A demo on this site is a figure a reader can push on, not an app. It gets a
 * frame, a plot, and a handful of controls, and it takes the colour of the tier
 * the reader is on through `--color-tier-500`. Keeping all of that here is what
 * makes thirteen demos look like one set.
 */

import {
  createContext,
  useContext,
  useId,
  useMemo,
  type ReactNode,
} from "react";

// The frame --------------------------------------------------------------

/**
 * The card a demo sits in.
 *
 * `caption` is the sentence from the Markdown block that says what to notice.
 * It is rendered under the title rather than under the figure, because a reader
 * needs it before they start pushing buttons.
 */
export function DemoFrame({
  title,
  caption,
  controls,
  children,
}: {
  title: string;
  caption?: string;
  controls?: ReactNode;
  children: ReactNode;
}) {
  return (
    <figure className="my-7 overflow-hidden rounded-xl border border-ink-800 bg-ink-900/70">
      <figcaption className="border-b border-ink-800 px-4 py-3">
        <div className="flex items-center gap-2">
          <span className="size-1.5 rounded-full bg-tier-500" />
          <span className="text-[11px] font-medium uppercase tracking-[0.14em] text-ink-400">
            Try it
          </span>
        </div>
        <h4 className="mt-1.5 text-[15px] font-medium text-ink-100">{title}</h4>
        {caption && (
          <p className="mt-1 text-[13px] leading-snug text-ink-400">{caption}</p>
        )}
      </figcaption>

      <div className="px-4 py-4">{children}</div>

      {controls && (
        <div className="grid gap-x-6 gap-y-3.5 border-t border-ink-800 bg-ink-950/40 px-4 py-4 sm:grid-cols-2">
          {controls}
        </div>
      )}
    </figure>
  );
}

// Controls ---------------------------------------------------------------

export function Slider({
  label,
  value,
  min,
  max,
  step = 1,
  format,
  onChange,
}: {
  label: ReactNode;
  value: number;
  min: number;
  max: number;
  step?: number;
  /** How the value reads beside the label. Defaults to the number itself. */
  format?: (value: number) => string;
  onChange: (value: number) => void;
}) {
  const id = useId();
  return (
    <div>
      <label
        htmlFor={id}
        className="flex items-baseline justify-between gap-2 text-[12px] text-ink-300"
      >
        <span>{label}</span>
        <span className="font-mono text-[12px] tabular-nums text-tier-400">
          {format ? format(value) : value}
        </span>
      </label>
      <input
        id={id}
        type="range"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(event) => onChange(Number(event.target.value))}
        className="mt-1.5 h-1.5 w-full cursor-pointer appearance-none rounded-full bg-ink-800 accent-[var(--color-tier-500)]"
      />
    </div>
  );
}

export function Choice<T extends string>({
  label,
  value,
  options,
  onChange,
}: {
  label: ReactNode;
  value: T;
  options: readonly { value: T; label: string }[];
  onChange: (value: T) => void;
}) {
  return (
    <div>
      <span className="text-[12px] text-ink-300">{label}</span>
      <div
        role="radiogroup"
        aria-label={typeof label === "string" ? label : undefined}
        className="mt-1.5 flex flex-wrap gap-1"
      >
        {options.map((option) => {
          const active = option.value === value;
          return (
            <button
              key={option.value}
              type="button"
              role="radio"
              aria-checked={active}
              onClick={() => onChange(option.value)}
              className={`rounded-md border px-2.5 py-1 text-[12px] transition ${
                active
                  ? "border-tier-500/50 bg-tier-500/15 text-ink-100"
                  : "border-ink-800 bg-ink-850 text-ink-400 hover:border-ink-700 hover:text-ink-200"
              }`}
            >
              {option.label}
            </button>
          );
        })}
      </div>
    </div>
  );
}

export function Toggle({
  label,
  checked,
  onChange,
}: {
  label: ReactNode;
  checked: boolean;
  onChange: (checked: boolean) => void;
}) {
  const id = useId();
  return (
    <label
      htmlFor={id}
      className="flex cursor-pointer select-none items-center gap-2 text-[12px] text-ink-300"
    >
      <input
        id={id}
        type="checkbox"
        checked={checked}
        onChange={(event) => onChange(event.target.checked)}
        className="size-3.5 cursor-pointer appearance-none rounded border border-ink-700 bg-ink-850 transition checked:border-tier-500 checked:bg-tier-500"
      />
      {label}
    </label>
  );
}

export function Action({
  children,
  onClick,
  tone = "primary",
}: {
  children: ReactNode;
  onClick: () => void;
  tone?: "primary" | "quiet";
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={
        tone === "primary"
          ? "rounded-md border border-tier-500/40 bg-tier-500/15 px-3 py-1.5 text-[12px] font-medium text-ink-100 transition hover:border-tier-500/70 hover:bg-tier-500/25"
          : "rounded-md border border-ink-800 bg-ink-850 px-3 py-1.5 text-[12px] text-ink-300 transition hover:border-ink-700 hover:text-ink-100"
      }
    >
      {children}
    </button>
  );
}

/** A row of buttons, which is how most demos drive their simulation. */
export function Actions({ children }: { children: ReactNode }) {
  return <div className="flex flex-wrap items-center gap-2">{children}</div>;
}

/** One labelled number, for whatever the demo wants the reader to watch. */
export function Readout({
  label,
  value,
  hint,
  tone = "plain",
}: {
  label: ReactNode;
  value: ReactNode;
  hint?: ReactNode;
  tone?: "plain" | "tier" | "good" | "bad";
}) {
  const colour =
    tone === "tier"
      ? "text-tier-400"
      : tone === "good"
        ? "text-good-500"
        : tone === "bad"
          ? "text-bad-500"
          : "text-ink-100";
  // A readout is built for a number, and a demo occasionally puts a short
  // sentence in one. Setting a sentence in 17px tabular mono makes it a wall,
  // so anything past a few characters drops to body type and wraps.
  const wordy = typeof value === "string" && value.length > 12;
  const valueClass = wordy
    ? `mt-0.5 text-[12.5px] leading-snug ${colour}`
    : `mt-0.5 font-mono text-[17px] tabular-nums ${colour}`;
  return (
    <div className="rounded-lg border border-ink-800 bg-ink-950/50 px-3 py-2">
      <div className="text-[10px] font-medium uppercase tracking-[0.12em] text-ink-500">
        {label}
      </div>
      <div className={valueClass}>{value}</div>
      {hint && <div className="mt-0.5 text-[11px] leading-snug text-ink-500">{hint}</div>}
    </div>
  );
}

/** A responsive strip of readouts. */
export function Readouts({ children }: { children: ReactNode }) {
  return (
    <div className="mt-3 grid grid-cols-2 gap-2 sm:grid-cols-4">{children}</div>
  );
}

// The plot ---------------------------------------------------------------

export type Scales = {
  /** Data x to pixels. */
  sx: (x: number) => number;
  /** Data y to pixels. */
  sy: (y: number) => number;
  /** Pixels back to data x, for pointer handling. */
  ix: (px: number) => number;
  /** Pixels back to data y, for pointer handling. */
  iy: (py: number) => number;
  xDomain: [number, number];
  yDomain: [number, number];
  /** The drawing area in pixels, inside the margins. */
  area: { left: number; right: number; top: number; bottom: number };
};

const ScaleContext = createContext<Scales | null>(null);

/** The scales of the enclosing `Plot`, for a child that needs them. */
export function useScales(): Scales {
  const scales = useContext(ScaleContext);
  if (!scales) throw new Error("useScales must be used inside a Plot");
  return scales;
}

const MARGIN = { left: 44, right: 14, top: 12, bottom: 30 };

/**
 * An SVG plot with linear axes.
 *
 * The plot scales to the width of its column and keeps its aspect ratio, so a
 * demo behaves on a phone without the demo having to think about it. Children
 * arrive as a function of the scales, which is what lets a demo draw in data
 * coordinates.
 */
export function Plot({
  width = 560,
  height = 240,
  xDomain,
  yDomain,
  xLabel,
  yLabel,
  xTicks = 5,
  yTicks = 4,
  tickFormat,
  onPointer,
  children,
}: {
  width?: number;
  height?: number;
  xDomain: [number, number];
  yDomain: [number, number];
  xLabel?: string;
  yLabel?: string;
  xTicks?: number;
  yTicks?: number;
  tickFormat?: (value: number, axis: "x" | "y") => string;
  /** Pointer events in data coordinates, for a demo the reader drags on. */
  onPointer?: (
    event: { x: number; y: number; type: "down" | "move" | "up" },
    native: React.PointerEvent<SVGSVGElement>,
  ) => void;
  children: (scales: Scales) => ReactNode;
}) {
  const scales = useMemo<Scales>(() => {
    const area = {
      left: MARGIN.left,
      right: width - MARGIN.right,
      top: MARGIN.top,
      bottom: height - MARGIN.bottom,
    };
    const [x0, x1] = xDomain;
    const [y0, y1] = yDomain;
    const spanX = x1 - x0 || 1;
    const spanY = y1 - y0 || 1;
    return {
      sx: (x) => area.left + ((x - x0) / spanX) * (area.right - area.left),
      sy: (y) => area.bottom - ((y - y0) / spanY) * (area.bottom - area.top),
      ix: (px) => x0 + ((px - area.left) / (area.right - area.left)) * spanX,
      iy: (py) => y0 + ((area.bottom - py) / (area.bottom - area.top)) * spanY,
      xDomain,
      yDomain,
      area,
    };
  }, [width, height, xDomain, yDomain]);

  const format = tickFormat ?? ((value: number) => shortNumber(value));

  function toData(event: React.PointerEvent<SVGSVGElement>) {
    const svg = event.currentTarget;
    const box = svg.getBoundingClientRect();
    const px = ((event.clientX - box.left) / box.width) * width;
    const py = ((event.clientY - box.top) / box.height) * height;
    return { x: scales.ix(px), y: scales.iy(py) };
  }

  return (
    <svg
      viewBox={`0 0 ${width} ${height}`}
      className="w-full touch-none select-none"
      style={{ aspectRatio: `${width} / ${height}` }}
      role="img"
      onPointerDown={
        onPointer
          ? (event) => {
              event.currentTarget.setPointerCapture(event.pointerId);
              onPointer({ ...toData(event), type: "down" }, event);
            }
          : undefined
      }
      onPointerMove={
        onPointer ? (event) => onPointer({ ...toData(event), type: "move" }, event) : undefined
      }
      onPointerUp={
        onPointer
          ? (event) => {
              event.currentTarget.releasePointerCapture(event.pointerId);
              onPointer({ ...toData(event), type: "up" }, event);
            }
          : undefined
      }
    >
      <g aria-hidden>
        {gridValues(yDomain, yTicks).map((value) => (
          <g key={`y${value}`}>
            <line
              x1={scales.area.left}
              x2={scales.area.right}
              y1={scales.sy(value)}
              y2={scales.sy(value)}
              stroke="var(--color-ink-800)"
              strokeWidth={1}
            />
            <text
              x={scales.area.left - 7}
              y={scales.sy(value)}
              textAnchor="end"
              dominantBaseline="middle"
              fontSize={10}
              fontFamily="var(--font-mono)"
              fill="var(--color-ink-500)"
            >
              {format(value, "y")}
            </text>
          </g>
        ))}
        {gridValues(xDomain, xTicks).map((value) => (
          <text
            key={`x${value}`}
            x={scales.sx(value)}
            y={scales.area.bottom + 15}
            textAnchor="middle"
            fontSize={10}
            fontFamily="var(--font-mono)"
            fill="var(--color-ink-500)"
          >
            {format(value, "x")}
          </text>
        ))}
        <line
          x1={scales.area.left}
          x2={scales.area.right}
          y1={scales.area.bottom}
          y2={scales.area.bottom}
          stroke="var(--color-ink-700)"
          strokeWidth={1}
        />
        {xLabel && (
          <text
            x={(scales.area.left + scales.area.right) / 2}
            y={height - 2}
            textAnchor="middle"
            fontSize={10}
            fill="var(--color-ink-500)"
          >
            {xLabel}
          </text>
        )}
        {yLabel && (
          <text
            x={10}
            y={(scales.area.top + scales.area.bottom) / 2}
            textAnchor="middle"
            fontSize={10}
            fill="var(--color-ink-500)"
            transform={`rotate(-90 10 ${(scales.area.top + scales.area.bottom) / 2})`}
          >
            {yLabel}
          </text>
        )}
      </g>

      <ScaleContext.Provider value={scales}>{children(scales)}</ScaleContext.Provider>
    </svg>
  );
}

/** A polyline through `points`, in data coordinates. */
export function Curve({
  points,
  stroke = "var(--color-tier-500)",
  width = 1.8,
  dashed = false,
  fill,
  opacity = 1,
}: {
  points: readonly (readonly [number, number])[];
  stroke?: string;
  width?: number;
  dashed?: boolean;
  /** When set, the area under the curve is filled down to the axis. */
  fill?: string;
  opacity?: number;
}) {
  const { sx, sy, yDomain } = useScales();
  if (points.length === 0) return null;
  const line = points
    .map(([x, y], i) => `${i === 0 ? "M" : "L"}${sx(x).toFixed(2)},${sy(y).toFixed(2)}`)
    .join(" ");
  const base = sy(Math.max(0, yDomain[0]));
  return (
    <>
      {fill && (
        <path
          d={`${line} L${sx(points[points.length - 1][0]).toFixed(2)},${base.toFixed(2)} L${sx(points[0][0]).toFixed(2)},${base.toFixed(2)} Z`}
          fill={fill}
          opacity={opacity}
        />
      )}
      <path
        d={line}
        fill="none"
        stroke={stroke}
        strokeWidth={width}
        strokeLinejoin="round"
        strokeLinecap="round"
        strokeDasharray={dashed ? "4 3" : undefined}
        opacity={opacity}
      />
    </>
  );
}

/** Bars from a histogram or a probability mass function, in data coordinates. */
export function Bars({
  bins,
  fill = "color-mix(in oklab, var(--color-tier-500) 55%, transparent)",
  stroke = "var(--color-tier-500)",
  gap = 1,
}: {
  bins: readonly { x0: number; x1: number; y: number }[];
  fill?: string;
  stroke?: string;
  gap?: number;
}) {
  const { sx, sy, yDomain } = useScales();
  const base = sy(Math.max(0, yDomain[0]));
  return (
    <>
      {bins.map((bin, i) => {
        const left = sx(bin.x0);
        const right = sx(bin.x1);
        const top = sy(bin.y);
        const w = Math.max(0, right - left - gap);
        const h = Math.max(0, base - top);
        if (h <= 0 || w <= 0) return null;
        return (
          <rect
            key={i}
            x={left + gap / 2}
            y={top}
            width={w}
            height={h}
            fill={fill}
            stroke={stroke}
            strokeWidth={0.6}
          />
        );
      })}
    </>
  );
}

/** A vertical rule at `x`, with an optional label at the top. */
export function Rule({
  x,
  label,
  colour = "var(--color-ink-400)",
  dashed = true,
}: {
  x: number;
  label?: string;
  colour?: string;
  dashed?: boolean;
}) {
  const { sx, area } = useScales();
  const px = sx(x);
  return (
    <>
      <line
        x1={px}
        x2={px}
        y1={area.top}
        y2={area.bottom}
        stroke={colour}
        strokeWidth={1.2}
        strokeDasharray={dashed ? "3 3" : undefined}
      />
      {label && (
        <text
          x={px}
          y={area.top - 1}
          textAnchor="middle"
          fontSize={10}
          fontFamily="var(--font-mono)"
          fill={colour}
        >
          {label}
        </text>
      )}
    </>
  );
}

/** Scattered points, in data coordinates. */
export function Points({
  points,
  r = 3.2,
  fill = "var(--color-tier-400)",
  stroke = "var(--color-ink-950)",
  opacity = 1,
}: {
  points: readonly (readonly [number, number])[];
  r?: number;
  fill?: string;
  stroke?: string;
  opacity?: number;
}) {
  const { sx, sy } = useScales();
  return (
    <>
      {points.map(([x, y], i) => (
        <circle
          key={i}
          cx={sx(x)}
          cy={sy(y)}
          r={r}
          fill={fill}
          stroke={stroke}
          strokeWidth={0.8}
          opacity={opacity}
        />
      ))}
    </>
  );
}

/** A small key, for a plot showing more than one thing. */
export function Legend({
  items,
}: {
  items: readonly { label: string; colour: string; dashed?: boolean }[];
}) {
  return (
    <div className="mt-2 flex flex-wrap items-center gap-x-4 gap-y-1">
      {items.map((item) => (
        <span key={item.label} className="flex items-center gap-1.5 text-[11px] text-ink-400">
          <span
            className="inline-block h-0 w-4 border-t-2"
            style={{
              borderColor: item.colour,
              borderTopStyle: item.dashed ? "dashed" : "solid",
            }}
          />
          {item.label}
        </span>
      ))}
    </div>
  );
}

// Helpers ----------------------------------------------------------------

function gridValues([lo, hi]: [number, number], count: number): number[] {
  const out: number[] = [];
  for (let i = 0; i <= count; i += 1) out.push(lo + ((hi - lo) * i) / count);
  return out;
}

function shortNumber(value: number): string {
  if (value === 0) return "0";
  const abs = Math.abs(value);
  if (abs >= 1000) return value.toFixed(0);
  if (abs >= 10) return value.toFixed(1);
  if (abs >= 1) return value.toFixed(2);
  return value.toFixed(2);
}
