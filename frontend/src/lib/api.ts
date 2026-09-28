/** The typed client for everything under /api. Every call is a read. */

export const TIERS = ["school", "undergrad", "postgrad", "research"] as const;

export type Tier = (typeof TIERS)[number];

export type TierInfo = { tier: Tier; label: string; blurb: string };

export type ChapterMeta = {
  slug: string;
  title: string;
  part: string;
  question: string;
  summary: string;
  builds_on: string;
  leads_to: string;
  minutes: Partial<Record<Tier, number>>;
  available: Tier[];
};

export type Question = { q: string; a: string };

/** One classwork or homework problem. `hint` is homework only. */
export type Problem = {
  title: string;
  problem: string;
  choices: string[];
  hint: string | null;
  answer: string;
  solution: string;
};

/** A tier's problems. Only the undergraduate and postgraduate tiers carry any. */
export type Problems = { classwork: Problem[]; homework: Problem[] };

export type TierBody = {
  tier: Tier;
  label: string;
  minutes: number | null;
  sources: string[];
  questions: Question[];
  problems: Problems;
  body: string;
};

export type Chapter = ChapterMeta & {
  opening: string;
  tiers: Partial<Record<Tier, TierBody>>;
  prev: { slug: string; title: string } | null;
  next: { slug: string; title: string } | null;
  index: number;
  count: number;
};

export type Part = { part: string; chapters: ChapterMeta[] };

export type SearchHit = {
  slug: string;
  title: string;
  part: string;
  question: string;
  summary: string;
  tiers: Tier[];
};

/** One PDF edition of the book: the complete one, or one tier's. */
export type BookEdition = {
  edition: "complete" | Tier;
  title: string;
  pages: number;
  bytes: number;
  url: string;
  built: string;
};

export class ApiError extends Error {
  constructor(
    message: string,
    readonly status: number,
  ) {
    super(message);
  }
}

async function request<T>(path: string): Promise<T> {
  const response = await fetch(path, { credentials: "same-origin" });
  if (!response.ok) {
    let detail = response.statusText;
    try {
      const body = await response.json();
      if (body?.detail) detail = String(body.detail);
    } catch {
      // A non-JSON error body still gives us the status text.
    }
    throw new ApiError(detail, response.status);
  }
  return (await response.json()) as T;
}

export const api = {
  chapters: () => request<{ parts: Part[]; tiers: TierInfo[] }>("/api/chapters"),
  chapter: (slug: string) => request<Chapter>(`/api/chapters/${slug}`),
  search: (q: string) =>
    request<{ query: string; hits: SearchHit[] }>(
      `/api/search?q=${encodeURIComponent(q)}`,
    ),
  book: () => request<{ editions: BookEdition[] }>("/api/book"),
  health: () =>
    request<{ ok: boolean; commit: string; chapters: number; tiers: Tier[]; book: number }>(
      "/api/health",
    ),
};
