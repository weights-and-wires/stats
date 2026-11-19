/**
 * The typed client for everything under /api.
 *
 * The book itself is public and every call for it is a read. Signing in adds
 * the teaching calls: classes, lessons, and slides, some of which write.
 */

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
  /** The tiers the chapter has a text for. */
  available: Tier[];
  /**
   * The levels the chapter is written at, which is the same list as
   * `available`. Most chapters are written at all four. A topic dedicated to
   * some levels, such as design of experiments at undergraduate and
   * postgraduate, lists only those.
   */
  levels: Tier[];
  /** True for a topic written at fewer than all four levels. */
  dedicated: boolean;
};

/** Where a chapter sits among the chapters written at one level. */
export type TierNav = {
  prev: { slug: string; title: string } | null;
  next: { slug: string; title: string } | null;
  /** Counts from 1, among the chapters at that level. */
  index: number;
  /** How many chapters that level has. */
  count: number;
};

/**
 * The tier to open a chapter at for a reader whose level is `preferred`: that
 * level if the chapter has it, otherwise the nearest level above, otherwise
 * the nearest below. The backend's `curriculum.nearest_tier` makes the same
 * choice for a lesson's default tier.
 */
export function nearestTier(available: readonly Tier[], preferred: Tier): Tier {
  if (available.includes(preferred) || available.length === 0) return preferred;
  const at = TIERS.indexOf(preferred);
  const above = TIERS.slice(at + 1).find((tier) => available.includes(tier));
  if (above) return above;
  const below = TIERS.slice(0, at).reverse().find((tier) => available.includes(tier));
  return below ?? available[0];
}

/** Whether a chapter is written at a level. A chapter from an older server without `levels` has every level. */
export function atLevel(chapter: Pick<ChapterMeta, "levels" | "available">, tier: Tier): boolean {
  return (chapter.levels ?? chapter.available ?? TIERS).includes(tier);
}

/**
 * A chapter's printed number from its slug: `22` for `22-the-linear-model`,
 * and `22a` for a chapter slotted in after it.
 */
export function chapterNumber(slug: string): string {
  const match = /^(\d+)([a-z]?)-/.exec(slug);
  return match ? `${Number(match[1])}${match[2]}` : "";
}

export type Question = { q: string; a: string };

/**
 * How a problem is answered. `mcq` has one correct choice, `msq` one or more,
 * and `nat` a number. `short` and `proof` are worked on paper.
 */
export type ProblemType = "mcq" | "msq" | "nat" | "short" | "proof";

/** 1 routine, 2 standard, 3 hard. */
export type Difficulty = 1 | 2 | 3;

/**
 * One classwork, homework, or practice problem. `hint` is homework and
 * practice only. The fields from `type` on came with problems v2, so an
 * older problem has them null or empty.
 *
 * Only a teacher gets `hint`, `answer`, `solution`, `correct`, and `numeric`
 * with the chapter. Anyone else gets them null or empty, and asks
 * `solutionsApi` for each part; `has_hint`, `checkable`, and `tolerance` say
 * what there is to ask for.
 */
export type Problem = {
  title: string;
  problem: string;
  choices: string[];
  hint: string | null;
  answer: string | null;
  solution: string | null;
  /** Whether the problem has a hint, whether or not it came with the chapter. */
  has_hint: boolean;
  /** Whether an answer is checked on the page: a choice problem with its letters, or a number. */
  checkable: boolean;
  /** How far a numerical answer may be from the value and still count. */
  tolerance: number | null;
  type: ProblemType | null;
  difficulty: Difficulty | null;
  /** The exam or book the problem is modelled on, such as `jam` or `cbse`. */
  style: string | null;
  topics: string[];
  /** The correct letters of an `mcq` or `msq` problem, such as `["B"]`. */
  correct: string[];
  /** The checked value of a `nat` problem. An answer within `tolerance` of `value` is right. */
  numeric: { value: number; tolerance: number } | null;
};

export type ProblemKind = "classwork" | "homework" | "practice";

/**
 * A tier's problems. The school, undergraduate, and postgraduate tiers carry
 * them. `practice` is the pool a reader draws from five at a time.
 */
export type Problems = { classwork: Problem[]; homework: Problem[]; practice: Problem[] };

/** A tier's "Going deeper" file, which the web book shows after the core body. */
export type DeepBody = {
  minutes: number | null;
  sources: { title: string; url: string }[];
  body: string;
};

export type TierBody = {
  tier: Tier;
  label: string;
  minutes: number | null;
  sources: string[];
  questions: Question[];
  problems: Problems;
  body: string;
  deep: DeepBody | null;
};

/** One section of a lecture video, which is also one slide. */
export type LectureSection = {
  id: string;
  title: string;
  /** Seconds into the video. */
  start: number;
  end: number;
  /** The slide: the section's final frame, as an absolute URL. */
  image: string | null;
  /** The narration, which doubles as the slide's speaker notes. */
  notes: string;
  /** The id of the core or deep section this slide teaches, when the manifest says. */
  book_section: string | null;
};

/** One chapter's lecture at one tier. Every URL in it is absolute. */
export type Lecture = {
  slug: string;
  tier: Tier;
  title: string;
  version: string;
  base_url: string;
  video: { src: string; duration: number; width: number; height: number; poster: string | null };
  captions: string | null;
  sections: LectureSection[];
};

/** A lecture without its sections, for an index of lectures. */
export type LectureSummary = {
  slug: string;
  tier: Tier;
  title: string;
  version: string;
  duration: number;
  poster: string | null;
  /** How many sections, and so slides, it has. */
  sections: number;
};

export type LectureListing = LectureSummary & { chapter_title: string; chapter_index: number; part: string };

/** An extra lecture, such as the advanced one, in the index: its kind is in `tier`. */
export type ExtraListing = Omit<LectureListing, "tier"> & { tier: "advanced" };

/** How many slides of one set one chapter has at one level. */
export type SlidesListing = { slug: string; tier: Tier; count: number };

export type Chapter = ChapterMeta & {
  opening: string;
  tiers: Partial<Record<Tier, TierBody>>;
  /** The chapter's lectures, by tier. Research never has one, and a tier not rendered yet has none. */
  lectures: Partial<Record<Tier, Lecture>>;
  /**
   * Longer lectures beside the tier lectures, by kind. `advanced` is an
   * advanced undergraduate lecture, offered at the undergraduate and
   * postgraduate levels. Its `tier` field holds the kind.
   */
  extra_lectures?: { advanced?: Lecture };
  /**
   * Each tier's student slides: its lecture's frames. A tier without a
   * lecture is absent. The server sends the same payload to everyone, so it
   * never holds the teacher slides. See `tierSlides`.
   */
  slides: Partial<Record<Tier, Slide[]>>;
  /**
   * Each tier's teacher slides: its authored deck, with speaker notes. Only
   * `loadTeachChapter` fills this in, for a teacher. See `tierSlides`.
   */
  teacher_slides?: Partial<Record<Tier, Slide[]>>;
  /** The neighbours and the position in the whole book, every level counted. */
  prev: { slug: string; title: string } | null;
  next: { slug: string; title: string } | null;
  index: number;
  count: number;
  /** The neighbours and the position among the chapters at each level the chapter has. */
  nav?: Partial<Record<Tier, TierNav>>;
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

export async function request<T>(path: string): Promise<T> {
  const response = await fetch(path, { credentials: "same-origin" });
  if (!response.ok) throw await failure(response);
  return (await response.json()) as T;
}

/**
 * The server's reason for a failed call. FastAPI sends a string for an error
 * it raised and a list of field errors for a body that failed validation.
 */
async function failure(response: Response): Promise<ApiError> {
  let detail = response.statusText;
  try {
    const body = await response.json();
    if (Array.isArray(body?.detail)) {
      detail = body.detail
        .map((entry: { msg?: string }) => entry?.msg)
        .filter(Boolean)
        .join("; ");
    } else if (body?.detail) {
      detail = String(body.detail);
    }
  } catch {
    // A non-JSON error body still gives us the status text.
  }
  return new ApiError(detail || response.statusText, response.status);
}

/**
 * A call that changes something. The server refuses any write without the
 * `X-Requested-With` header, which a form on another site cannot set, so this
 * is the one place writes are made. A 204 comes back as `undefined`.
 */
export async function send<T>(method: "POST" | "PUT" | "PATCH" | "DELETE", path: string, body?: unknown): Promise<T> {
  const response = await fetch(path, {
    method,
    credentials: "same-origin",
    headers: { "Content-Type": "application/json", "X-Requested-With": "stats" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (!response.ok) throw await failure(response);
  if (response.status === 204) return undefined as T;
  const text = await response.text();
  return (text ? JSON.parse(text) : undefined) as T;
}

/* ------------------------------------------------------------------------
   Signing in, classes, lessons, and slides.
   ------------------------------------------------------------------------ */

export type Role = "teacher" | "student";

/** A new account is `pending` until the teacher approves it. A teacher is always `approved`. */
export type AccountStatus = "pending" | "approved" | "rejected";

export type User = {
  id: number;
  username: string;
  name: string;
  email: string;
  role: Role;
  is_admin: boolean;
  /** Whether the account can sign in here with its username and a password. */
  has_password?: boolean;
  /** The teacher viewing the site as this student, when that's what's happening. */
  impersonator?: { id: number; username: string; name: string } | null;
  status: AccountStatus;
};

/** A student waiting for the teacher's approval, or one the teacher turned away. */
export type AccountRequest = {
  id: number;
  username: string;
  name: string;
  email: string;
  status: AccountStatus;
  /** Signs in with a password on this site, not through the identity provider. */
  local_account: boolean;
  created_at: string;
  last_login_at: string;
  reviewed_at: string | null;
};

/** The chapters a student may read: granted one by one, and opened by their lessons. */
export type StudentGrants = { granted: string[]; from_lessons: string[] };

export type Registration = "open" | "invite" | "off";

export type AuthState = {
  user: User | null;
  /**
   * `configured` is the teacher's sign-in through the identity provider,
   * `dev_login` is the local stand-in, and `registration` says who may
   * create an account on this site.
   */
  auth: { configured: boolean; dev_login: boolean; registration: Registration };
};

export type LessonStatus = "draft" | "planned" | "taught";

/**
 * `"{tier}:{kind}:{index}"`, such as `"undergrad:homework:2"` or
 * `"school:practice:14"`. The index counts from 0.
 */
export type ProblemRef = string;

export type TierOverview = {
  minutes: number | null;
  words: number;
  /** Core sections, with ids starting `s-`. */
  sections: { id: string; title: string }[];
  /** "Going deeper" sections, with ids starting `d-`. */
  deep_sections: { id: string; title: string }[];
  deep_minutes: number | null;
  demos: string[];
  questions: number;
  classwork: number;
  homework: number;
  practice: number;
  /** How many student slides the tier has: its lecture's frames, with ids starting `lecture:`. */
  slides: number;
  /** How many teacher slides the tier has: its authored deck's, with ids starting `deck:`. */
  teacher_slides: number;
  lecture: LectureSummary | null;
};

export type ChapterOverview = {
  slug: string;
  title: string;
  part: string;
  index: number;
  question: string;
  summary: string;
  /** The levels the chapter is written at. `tiers` holds exactly these. */
  levels: Tier[];
  /** True for a topic written at fewer than all four levels. */
  dedicated: boolean;
  tiers: Partial<Record<Tier, TierOverview>>;
  /** Where the signed-in teacher has already planned this chapter. */
  used_in: { class_id: number; class_name: string; lesson_id: number; tier: Tier; scheduled_on: string | null }[];
};

export type Overview = {
  totals: {
    chapters: number;
    sections: number;
    demos: number;
    questions: number;
    classwork: number;
    homework: number;
    practice: number;
    deep_sections: number;
    slides: number;
    teacher_slides: number;
    lectures: number;
  };
  chapters: ChapterOverview[];
};

/**
 * One slide.
 *
 * - A deck slide is a teacher slide, from the tier's authored deck. Its id is
 *   `deck:<id>`, and its kind is `title` (the opening slide, whose body is the
 *   subtitle), `section` (a section's divider), or `slide`. Its body is
 *   Markdown.
 * - A `lecture` slide is a student slide, a section of the lecture video: its
 *   id is `lecture:<section id>` and `image` is its final frame.
 * - A `custom` slide is one a teacher wrote, in Markdown with mathematics. It
 *   appears in both sets.
 *
 * `start` and `end` are the stretch of the lecture video the slide plays, and
 * `video` names that lecture section; all three are null when it plays none.
 * `section` and `subsection` are the deck headings above a deck slide.
 * `notes` is the speaker notes, the narration, or the teacher's notes, and is
 * empty for a student.
 */
export type Slide = {
  id: string;
  kind: "title" | "section" | "slide" | "lecture" | "custom";
  title: string;
  body: string;
  notes: string;
  image: string | null;
  start: number | null;
  end: number | null;
  book_section: string | null;
  section: string | null;
  subsection: string | null;
  video: string | null;
};

/** True for a slide from an authored deck. */
export function isDeckSlide(slide: Pick<Slide, "kind">): boolean {
  return slide.kind === "title" || slide.kind === "section" || slide.kind === "slide";
}

/**
 * The two sets of a tier's slides. The student slides are the lecture's
 * frames, and everyone gets them. The teacher slides are the authored deck,
 * and only a teacher gets them.
 */
export type SlideSet = "student" | "teacher";

export const SLIDE_SET_LABEL: Record<SlideSet, string> = {
  student: "Student slides",
  teacher: "Teacher slides",
};

/**
 * One set of a tier's slides from a chapter. The teacher set is empty unless
 * the chapter came from `loadTeachChapter`.
 */
export function tierSlides(chapter: Pick<Chapter, "slides" | "teacher_slides">, tier: Tier, set: SlideSet = "student"): Slide[] {
  return (set === "teacher" ? chapter.teacher_slides?.[tier] : chapter.slides?.[tier]) ?? [];
}

export type Deck = {
  slug: string;
  title: string;
  tier: Tier;
  /** The tier's lecture, which slides with `start` and `end` play from, or null. */
  lecture: Lecture | null;
  /** Which set of the tier's slides this is. */
  set: SlideSet;
  slides: Slide[];
  /** Set on a lesson's deck, which is the tier's slides as that lesson changes them. */
  lesson_id?: number;
  lesson_title?: string;
  /** The lesson's notes for the teacher. Empty for a student. */
  teacher_notes?: string;
};

/** A slide a teacher wrote for one lesson, placed after the slide `after` names. */
export type ExtraSlide = { id: string; title: string; body: string; notes: string; after: string | null };

export type ClassSummary = {
  id: number;
  name: string;
  description: string;
  default_tier: Tier | null;
  /** Only the class's teacher sees it. */
  join_code?: string;
  teacher: { id: number; name: string };
  students: number;
  lessons: number;
  next_lesson: { id: number; title: string; scheduled_on: string | null } | null;
};

export type Student = {
  id: number;
  name: string;
  username: string;
  email: string;
  tier: Tier | null;
  note: string;
  joined_at: string;
  done: number;
};

export type Tailoring = {
  user_id: number;
  tier: Tier | null;
  note: string;
  skip: boolean;
  extra_problems: ProblemRef[];
};

export type Lesson = {
  id: number;
  /** Null for a standalone lesson, which only its members see. */
  class_id: number | null;
  class_name: string | null;
  share_code: string;
  /** The link a student opens to join this lesson: `{site}/join/{share_code}`. */
  share_url: string;
  audience: Audience;
  members: MemberRef[];
  progress_summary: ProgressSummary;
  position: number;
  title: string;
  chapter_slug: string;
  chapter_title: string;
  tier: Tier;
  scheduled_on: string | null;
  duration_minutes: number | null;
  status: LessonStatus;
  objectives: string;
  teacher_notes: string;
  student_notes: string;
  /**
   * Section ids to teach, or null for the tier's core sections. Deep
   * sections, with ids starting `d-`, are taught only when listed.
   */
  sections: string[] | null;
  /** Classwork and homework to set, or null for all of the tier's. */
  problems: ProblemRef[] | null;
  /** Practice refs in the order a student sees them, or null for the whole pool. */
  practice: ProblemRef[] | null;
  /** How many pool problems a student sees first, and how many count toward the percent. The default is 5. */
  practice_visible: number;
  /** Whether a student may ask for more of the pool with "Solve more". */
  practice_more: boolean;
  /** Slide ids hidden from the deck, in either set: `lecture:<section>` for a student slide, `deck:<id>` for a teacher slide. Each set honours its own ids. */
  hidden_slides: string[];
  extra_slides: ExtraSlide[];
  tailoring: Tailoring[];
  done: number;
};

/** A lesson as one student sees it, with their tailoring already applied. */
export type StudentLesson = {
  id: number;
  class_id: number | null;
  class_name: string | null;
  teacher_name: string;
  /** `/learn/lessons/{id}/slides`. */
  slides_url: string;
  progress: LessonProgress;
  position: number;
  title: string;
  chapter_slug: string;
  chapter_title: string;
  tier: Tier;
  /** The day the lesson is taught. */
  scheduled_on: string | null;
  /** The day the lesson's homework is due. */
  due_on: string | null;
  duration_minutes: number | null;
  status: LessonStatus;
  objectives: string;
  student_notes: string;
  /** The teacher's note to this student alone. */
  note: string;
  sections: string[] | null;
  problems: ProblemRef[] | null;
  /** The pool this student may open, in order. The first `practice_visible` show at once. */
  practice: ProblemRef[];
  practice_visible: number;
  practice_more: boolean;
  done: boolean;
};

export type TeacherClass = Omit<ClassSummary, "students" | "lessons"> & { students: Student[]; lessons: Lesson[] };

export type StudentClass = Omit<ClassSummary, "lessons"> & { lessons: StudentLesson[] };

export type ClassProgress = {
  lessons: { id: number; title: string }[];
  students: { id: number; name: string }[];
  /** Lesson id to the ids of the students who have marked it done. */
  done: Record<string, number[]>;
};

export type LessonEdit = Partial<
  Pick<
    Lesson,
    | "title"
    | "tier"
    | "scheduled_on"
    | "duration_minutes"
    | "status"
    | "objectives"
    | "teacher_notes"
    | "student_notes"
    | "sections"
    | "problems"
    | "practice"
    | "practice_visible"
    | "practice_more"
    | "hidden_slides"
    | "extra_slides"
    | "class_id"
    | "audience"
  >
>;

export type NewLesson = {
  chapter_slug: string;
  tier?: Tier;
  title?: string;
  scheduled_on?: string | null;
  duration_minutes?: number | null;
  status?: LessonStatus;
  position?: number;
};

export type ClassEdit = { name?: string; description?: string; default_tier?: Tier | null };

/* ------------------------------------------------------------------------
   Teaching v2: accounts, sharing, progress, and the dashboards.
   ------------------------------------------------------------------------ */

/** `class`: every student in the lesson's class. `selected`: only its members. */
export type Audience = "class" | "selected";

export type MemberRef = { id: number; name: string; username: string };

export type StudentRef = MemberRef;

export type ProblemStatus = "attempted" | "solved" | "stuck";

export type ProgressState = "not_started" | "in_progress" | "completed";

/** How far one student has got with one lesson. */
export type LessonProgress = {
  percent: number;
  state: ProgressState;
  needs_help: boolean;
  sections_total: number;
  /** Classwork and homework set. */
  problems_total: number;
  /** Pool problems the student may open. */
  practice_total: number;
  /** Pool problems the percent asks for: `practice_visible`, or the whole pool when it is smaller. */
  practice_required: number;
  /** Pool problems marked attempted or solved, which may run past `practice_required`. */
  practice_done: number;
  /** Ids of the sections the student has marked read. */
  sections_done: string[];
  /** Problem ref to the student's own status for it. Unmarked problems are absent. */
  problems: Record<ProblemRef, ProblemStatus>;
  slides_seen: number;
  slides_total: number;
  first_opened_at: string | null;
  last_opened_at: string | null;
  completed_at: string | null;
  /** The latest of any of the above. */
  last_activity_at: string | null;
};

export type ProgressSummary = {
  students: number;
  not_started: number;
  in_progress: number;
  completed: number;
  needs_help: number;
  average_percent: number;
};

export type LessonListItem = {
  id: number;
  title: string;
  chapter_slug: string;
  chapter_title: string;
  tier: Tier;
  status: LessonStatus;
  scheduled_on: string | null;
  /** When the homework is due, if the lesson sets a date. */
  due_on: string | null;
  class_id: number | null;
  class_name: string | null;
  audience: Audience;
  share_code: string;
  share_url: string;
  members: MemberRef[];
  progress_summary: ProgressSummary;
  created_at: string;
  updated_at: string;
};

export type NewLessonV2 = {
  chapter_slug: string;
  tier?: Tier;
  title?: string;
  class_id?: number | null;
  audience?: Audience;
  member_ids?: number[];
  status?: LessonStatus;
  scheduled_on?: string | null;
  duration_minutes?: number | null;
  objectives?: string;
  student_notes?: string;
  sections?: string[] | null;
  problems?: ProblemRef[] | null;
  practice?: ProblemRef[] | null;
  practice_visible?: number | null;
  practice_more?: boolean;
};

export type LessonProgressReport = {
  lesson_id: number;
  items: { sections: { id: string; title: string }[]; problems: { ref: ProblemRef; title: string }[] };
  students: { student: StudentRef; progress: LessonProgress }[];
};

export type StudentSummary = StudentRef & {
  email: string;
  /** Whether the student signed up on this site, so a teacher can reset their password. */
  local_account: boolean;
  /** Whether the student can sign in here with their username and a password. */
  has_password?: boolean;
  /** Pending or rejected only on a student's own page; the students list holds approved students. */
  status: AccountStatus;
  classes: { id: number; name: string }[];
  lessons_assigned: number;
  lessons_completed: number;
  lessons_in_progress: number;
  average_percent: number;
  needs_help: number;
  last_activity_at: string | null;
  joined_at: string;
};

export type StudentDetail = StudentSummary & {
  lessons: {
    lesson: Pick<LessonListItem, "id" | "title" | "chapter_title" | "status" | "scheduled_on" | "class_id" | "class_name">;
    tier: Tier;
    progress: LessonProgress;
    /** Titles for the items in `progress`, so the teacher sees names rather than ids. */
    items: { sections: { id: string; title: string }[]; problems: { ref: ProblemRef; title: string }[] };
  }[];
  activity: ActivityItem[];
  /** Time spent, sections seen, and problems, across the book. */
  work: StudentWork;
};

export type ActivityKind = "joined" | "opened" | "section" | "solved" | "attempted" | "stuck" | "completed";

export type ActivityItem = {
  at: string;
  kind: ActivityKind;
  student: StudentRef;
  lesson: { id: number; title: string } | null;
  class: { id: number; name: string } | null;
  /** The section or problem title, when the kind names one. */
  detail: string | null;
};

export type AttentionItem = {
  kind: "stuck" | "inactive" | "not_started";
  student: StudentRef;
  lesson: { id: number; title: string } | null;
  detail: string;
  since: string | null;
};

export type TeacherDashboard = {
  role: "teacher";
  counts: {
    students: number;
    classes: number;
    lessons_live: number;
    lessons_draft: number;
    needs_help: number;
    average_percent: number;
  };
  needs_attention: AttentionItem[];
  /** Live lessons that aren't taught yet, soonest first, undated last. */
  upcoming: LessonListItem[];
  /** The lesson to present next: the soonest from today, else the first undated one. */
  next_lesson: LessonListItem | null;
  /** Newest first, at most 30. */
  activity: ActivityItem[];
  classes: ClassSummary[];
  /** How much of the book each class covers, then the standalone lessons when there are any. */
  coverage: Coverage[];
  /** Each student's last seven days, most active first. */
  week?: StudentWeek[];
};

/** One student's last seven days. Times are active seconds; `solutions` counts those opened before solving. */
export type StudentWeek = {
  student: StudentRef;
  reading_seconds: number;
  question_seconds: number;
  answers: number;
  solved: number;
  solutions: number;
  last_active: string | null;
};

export type StudentDashboard = {
  role: "student";
  /** The lesson to pick up next: the most recently opened unfinished one, else the next due. */
  continue: StudentLesson | null;
  lessons: StudentLesson[];
  classes: { id: number; name: string; teacher_name: string }[];
  /** Dates an unfinished lesson asks for, soonest first: the lesson's own, and its homework's. */
  due: DueItem[];
  /** The practice pools across every lesson. `beyond` counts problems solved past what a lesson asks. */
  practice: { required: number; done: number; beyond: number };
  /** The lectures of the student's lessons, most recently opened first, at most six. */
  lectures: (LectureSummary & { chapter_title: string; lesson_id: number; lesson_title: string })[];
  /** What "My course" holds. */
  course: { lessons: number; chapters: number };
  stats: { assigned: number; completed: number; in_progress: number; average_percent: number };
  /** Every problem the student has touched in the book, and what they opened. */
  problems?: ProblemTally;
};

export type Dashboard = TeacherDashboard | StudentDashboard;

export type JoinPreview = {
  kind: "class" | "lesson";
  code: string;
  title: string;
  teacher_name: string;
  chapter_title: string | null;
  tier: Tier | null;
  class_name: string | null;
};

export type JoinResult = {
  kind: "class" | "lesson";
  /** The lesson is still a draft, so it appears once the teacher publishes it. */
  pending: boolean;
  class: ClassSummary | null;
  lesson: StudentLesson | null;
};

/** One class's reach into the book. `class_id` is null for the teacher's standalone lessons. */
export type Coverage = {
  class_id: number | null;
  name: string;
  /** In book order. A chapter is `live` when any of its lessons is, and `draft` when all are drafts. */
  chapters: { slug: string; status: "live" | "draft" }[];
  live: number;
  /** Chapters in the book. */
  total: number;
};

export type DueItem = {
  kind: "lesson" | "homework";
  on: string;
  overdue: boolean;
  lesson_id: number;
  title: string;
  chapter_slug: string;
  chapter_title: string;
  tier: Tier;
  class_name: string | null;
  percent: number;
};

export const api = {
  chapters: () => request<{ parts: Part[]; tiers: TierInfo[] }>("/api/chapters"),
  chapter: (slug: string) => request<Chapter>(`/api/chapters/${slug}`),
  search: (q: string) =>
    request<{ query: string; hits: SearchHit[] }>(
      `/api/search?q=${encodeURIComponent(q)}`,
    ),
  book: () => request<{ editions: BookEdition[] }>("/api/book"),
  health: () =>
    request<{ ok: boolean; commit: string; chapters: number; lectures: number; tiers: Tier[]; book: number }>(
      "/api/health",
    ),
  /**
   * One set of a tier's slides as a deck: the student set, the lecture's
   * frames, by default. The teacher set is refused to anyone but a teacher.
   */
  slides: (slug: string, tier: Tier, set: SlideSet = "student") =>
    request<Deck>(`/api/chapters/${slug}/slides?tier=${encodeURIComponent(tier)}${set === "teacher" ? "&set=teacher" : ""}`),
  lectures: () =>
    request<{ tiers: Tier[]; lectures: LectureListing[]; extras?: ExtraListing[]; slides: SlidesListing[] }>("/api/lectures"),
  lecture: (slug: string, tier: Tier) => request<Lecture>(`/api/lectures/${slug}/${tier}`),

  me: () => request<AuthState>("/api/auth/me"),
  logout: () => send<{ logout_url: string | null }>("POST", "/api/auth/logout"),
  devLogin: (body: { username: string; name?: string; role: Role; is_admin?: boolean }) =>
    send<unknown>("POST", "/api/auth/dev-login", body),

  overview: () => request<Overview>("/api/teach/overview"),

  classes: () => request<ClassSummary[]>("/api/classes"),
  teacherClass: (id: number | string) => request<TeacherClass>(`/api/classes/${id}`),
  studentClass: (id: number | string) => request<StudentClass>(`/api/classes/${id}`),
  createClass: (body: { name: string; description?: string; default_tier?: Tier | null }) =>
    send<TeacherClass>("POST", "/api/classes", body),
  updateClass: (id: number, body: ClassEdit) => send<TeacherClass>("PATCH", `/api/classes/${id}`, body),
  deleteClass: (id: number) => send<void>("DELETE", `/api/classes/${id}`),
  rotateJoinCode: (id: number) => send<TeacherClass>("POST", `/api/classes/${id}/join-code`),
  updateStudent: (classId: number, userId: number, body: { tier?: Tier | null; note?: string }) =>
    send<Student>("PATCH", `/api/classes/${classId}/students/${userId}`, body),
  removeStudent: (classId: number, userId: number) =>
    send<void>("DELETE", `/api/classes/${classId}/students/${userId}`),
  progress: (classId: number | string) => request<ClassProgress>(`/api/classes/${classId}/progress`),
  joinClass: (code: string) => send<ClassSummary>("POST", "/api/classes/join", { code }),

  addLesson: (classId: number, body: NewLesson) => send<Lesson>("POST", `/api/classes/${classId}/lessons`, body),
  reorderLessons: (classId: number, order: number[]) =>
    send<Lesson[]>("POST", `/api/classes/${classId}/lessons/reorder`, { order }),
  lesson: (id: number | string) => request<Lesson>(`/api/lessons/${id}`),
  studentLesson: (id: number | string) => request<StudentLesson>(`/api/lessons/${id}`),
  updateLesson: (id: number, body: LessonEdit) => send<Lesson>("PATCH", `/api/lessons/${id}`, body),
  deleteLesson: (id: number) => send<void>("DELETE", `/api/lessons/${id}`),
  duplicateLesson: (id: number, classId?: number) =>
    send<Lesson>("POST", `/api/lessons/${id}/duplicate`, classId === undefined ? {} : { class_id: classId }),
  tailor: (lessonId: number, userId: number, body: Partial<Omit<Tailoring, "user_id">>) =>
    send<Tailoring>("PUT", `/api/lessons/${lessonId}/tailoring/${userId}`, body),
  untailor: (lessonId: number, userId: number) =>
    send<void>("DELETE", `/api/lessons/${lessonId}/tailoring/${userId}`),
  /**
   * A lesson's deck. With no `set`, a teacher gets the teacher set and a
   * student the student set. A student asking for the teacher set is refused.
   */
  lessonSlides: (id: number | string, set?: SlideSet) =>
    request<Deck>(`/api/lessons/${id}/slides${set ? `?set=${set}` : ""}`),

  myLessons: () => request<StudentLesson[]>("/api/me/lessons"),
  markDone: (id: number, done: boolean) => send<StudentLesson>("PUT", `/api/lessons/${id}/progress`, { done }),

  // Accounts on this site.
  register: (body: { username: string; name: string; password: string; code?: string }) =>
    send<AuthState & { joined: JoinResult | null }>("POST", "/api/auth/register", body),
  signInLocal: (body: { username: string; password: string }) => send<AuthState>("POST", "/api/auth/signin", body),
  /** `current` is left out when setting a first password. */
  changePassword: (body: { current?: string; new: string }) => send<void>("POST", "/api/auth/password", body),
  stopImpersonating: () => send<AuthState>("POST", "/api/auth/impersonate/stop"),

  // Share codes and links.
  joinPreview: (code: string) => request<JoinPreview>(`/api/join/${encodeURIComponent(code)}`),
  join: (code: string) => send<JoinResult>("POST", "/api/join", { code }),

  // The teacher's lessons, standalone ones included.
  allLessons: () => request<LessonListItem[]>("/api/lessons"),
  createLesson: (body: NewLessonV2) => send<Lesson>("POST", "/api/lessons", body),
  setMembers: (id: number, userIds: number[]) => send<Lesson>("PUT", `/api/lessons/${id}/members`, { user_ids: userIds }),
  rotateShareCode: (id: number) => send<Lesson>("POST", `/api/lessons/${id}/share-code`),
  lessonProgress: (id: number | string) => request<LessonProgressReport>(`/api/lessons/${id}/progress`),

  // The teacher's students.
  students: () => request<StudentSummary[]>("/api/students"),
  student: (id: number | string) => request<StudentDetail>(`/api/students/${id}`),
  /** Sets a student's password to `password`, or to a random one when it's left out. */
  resetPassword: (id: number, password?: string) =>
    send<{ password: string; username: string }>(
      "POST",
      `/api/students/${id}/reset-password`,
      password ? { password } : undefined,
    ),
  impersonate: (id: number) => send<AuthState>("POST", `/api/students/${id}/impersonate`),
  // Approving accounts, and granting chapters.
  approvals: () => request<AccountRequest[]>("/api/approvals"),
  review: (id: number, status: AccountStatus) => send<AccountRequest>("PUT", `/api/approvals/${id}`, { status }),
  grants: (id: number | string) => request<StudentGrants>(`/api/students/${id}/grants`),
  setGrants: (id: number | string, chapters: string[]) =>
    send<StudentGrants>("PUT", `/api/students/${id}/grants`, { chapters }),

  // A student's own progress through a lesson.
  openedLesson: (id: number) => send<LessonProgress>("POST", `/api/lessons/${id}/opened`),
  markItem: (id: number, body: { kind: "section" | "problem"; item: string; status: "done" | ProblemStatus | null }) =>
    send<LessonProgress>("PUT", `/api/lessons/${id}/items`, body),
  slidesSeen: (id: number, seen: number) => send<LessonProgress>("PUT", `/api/lessons/${id}/slides`, { seen }),

  dashboard: () => request<Dashboard>("/api/dashboard"),
};

/* ------------------------------------------------------------------------
   Platform phase 2, home and course (agent B1): the student's course.
   ------------------------------------------------------------------------ */

/** A student's lessons from one class, in the teacher's order. `class` is null for lessons shared without a class. */
export type CourseGroup = {
  class: { id: number; name: string; teacher_name: string } | null;
  lessons: StudentLesson[];
};

/** A chapter in a student's course, with the ids of the lessons that cover it, in course order. */
export type CourseChapter = { slug: string; title: string; index: number; lessons: number[] };

/** Everything a student's teachers shared with them. */
export type Course = { groups: CourseGroup[]; chapters: CourseChapter[] };

export const courseApi = {
  /** The signed-in student's course. A teacher gets 403. */
  course: () => request<Course>("/api/me/course"),
};

/* ------------------------------------------------------------------------
   Platform phase 2, teaching (agent B2): the teaching book, homework due
   dates, and the lesson editor's full set of fields.
   ------------------------------------------------------------------------ */

/**
 * The date a lesson's homework is due, as `YYYY-MM-DD`, or null. The server
 * sends it on `Lesson`, `StudentLesson`, and `LessonListItem`.
 */
export type LessonDue = { due_on: string | null };

/** A lesson as its teacher sees it, with its homework due date. */
export type TeachLesson = Lesson & LessonDue;

/** Every field a create or an edit may set. Leave a field out to keep it. */
export type LessonFields = LessonEdit & {
  due_on?: string | null;
  scheduled_on?: string | null;
};

/** A new lesson with any of its fields, in a class or standalone. */
export type NewLessonFull = NewLessonV2 &
  LessonFields & { hidden_slides?: string[]; extra_slides?: ExtraSlide[]; teacher_notes?: string };

/** One chapter of the teaching book, with the lessons the class has for it, in class order. */
export type TeachingBookChapter = {
  slug: string;
  title: string;
  part: string;
  index: number;
  /** The levels the chapter is written at. */
  levels: Tier[];
  /** True for a topic written at fewer than all four levels. */
  dedicated: boolean;
  lessons: TeachLesson[];
  /**
   * `share` is the part of the chapter's core sections that its
   * best-covering lesson teaches, from 0 to 1. `published` says whether any
   * of its lessons reaches students yet.
   */
  coverage: { share: number; published: boolean };
};

/** The whole book through one class, or through the teacher's standalone lessons when `class` is null. */
export type TeachingBook = {
  class: ClassSummary | null;
  chapters: TeachingBookChapter[];
  /** Chapters with a lesson, chapters with a published lesson, and the mean share. */
  coverage: { chapters: number; included: number; published: number; share: number };
};

export const teachApi = {
  /** How many teacher slides each chapter and level has. Teachers only. */
  slideCounts: () => request<{ slides: SlidesListing[] }>("/api/teach/slides"),
  /** Every tier's teacher slides for one chapter, keyed by tier. Teachers only. */
  chapterSlides: (slug: string) =>
    request<{ slug: string; slides: Partial<Record<Tier, Slide[]>> }>(`/api/teach/chapters/${slug}/slides`),
  /** The teaching book through a class, or through standalone lessons when `classId` is null. */
  book: (classId: number | null) =>
    request<TeachingBook>(classId === null ? "/api/teach/book" : `/api/teach/book?class_id=${classId}`),
  lesson: (id: number | string) => request<TeachLesson>(`/api/lessons/${id}`),
  /** A lesson in a class, which starts as a draft. */
  addToClass: (classId: number, body: { chapter_slug: string; tier?: Tier } & LessonFields) =>
    send<TeachLesson>("POST", `/api/classes/${classId}/lessons`, body),
  /** A lesson in a class or standalone, which starts as planned unless `status` says otherwise. */
  create: (body: NewLessonFull) => send<TeachLesson>("POST", "/api/lessons", body),
  update: (id: number, body: LessonFields) => send<TeachLesson>("PATCH", `/api/lessons/${id}`, body),
  duplicate: (id: number, classId?: number | null) =>
    send<TeachLesson>("POST", `/api/lessons/${id}/duplicate`, classId == null ? {} : { class_id: classId }),
};

/* ------------------------------------------------------------------------
   The answer ladder: each part of a problem served once the student has
   earned it, and the student's record of what they answered, opened, and
   solved. The backend's `solutions` module has the rules.
   ------------------------------------------------------------------------ */

export type ProblemPart = "hint" | "answer" | "solution";

/**
 * How a problem ended for a student. `own` is solved with nothing open,
 * `hint` solved after the hint, `answer` a checked problem solved after its
 * answer was shown, `solution` the solution open before solving, and `tried`
 * not solved yet.
 */
export type ProblemOutcome = "own" | "hint" | "answer" | "solution" | "tried";

/** What one student has done with one problem. Times are UTC with milliseconds. */
export type ProblemRecord = {
  ref: ProblemRef;
  /** A written answer, compared with the answer rather than checked. */
  paper: boolean;
  /** When each part was first opened. */
  revealed: Partial<Record<ProblemPart, string>>;
  /** How many answers were checked or submitted. */
  tries: number;
  tried_at: string | null;
  solved_at: string | null;
  /** Which answer solved it, counting from 1. */
  solved_try: number | null;
  /** A written problem: how the student marked themselves against the answer. */
  self_mark: "right" | "wrong" | null;
  last_answer: string | string[] | null;
  last_correct: boolean | null;
  outcome: ProblemOutcome | null;
  /** 1 on your own, 0.75 with the hint, 0.25 after the answer, 0 after the solution. */
  credit: number;
  /** The parts still shut, each with what opens it. */
  locked: Partial<Record<ProblemPart, string>>;
};

/**
 * A count of problems. `hints`, `answers`, and `solutions` count problems
 * whose part was open before they were solved, or that aren't solved yet.
 */
export type ProblemTally = Record<ProblemOutcome, number> & {
  touched: number;
  solved: number;
  first_try: number;
  hints: number;
  answers: number;
  solutions: number;
  credit: number;
};

/** A student's record of a chapter's problems. `recorded` is false for a teacher, whose work isn't kept. */
export type ChapterRecord = {
  recorded: boolean;
  problems: Record<ProblemRef, ProblemRecord>;
  tally: ProblemTally;
};

export type RevealResult = {
  ref: ProblemRef;
  part: ProblemPart;
  text: string;
  /** For the answer: the correct letters and the checked value. */
  correct?: string[];
  numeric?: { value: number; tolerance: number } | null;
  /** The student's record after the reveal, or null when nothing is recorded. */
  record: ProblemRecord | null;
};

export const solutionsApi = {
  /** The signed-in reader's record of a chapter's problems. */
  record: (slug: string) => request<ChapterRecord>(`/api/problems/${slug}`),
  /** One part of a problem. A part the ladder hasn't reached yet fails with 409. */
  reveal: (slug: string, ref: ProblemRef, part: ProblemPart) =>
    send<RevealResult>("POST", `/api/problems/${slug}/reveal`, { ref, part }),
  /** An answer to a checked problem: the letters picked, or a number as typed. */
  check: (slug: string, ref: ProblemRef, answer: string | string[]) =>
    send<{ ref: ProblemRef; correct: boolean; record: ProblemRecord | null }>("POST", `/api/problems/${slug}/check`, {
      ref,
      answer,
    }),
  /** A written answer, kept as typed. */
  attempt: (slug: string, ref: ProblemRef, answer: string) =>
    send<{ ref: ProblemRef; record: ProblemRecord | null }>("POST", `/api/problems/${slug}/attempt`, { ref, answer }),
  /** A written problem: the student's own word, once they've seen the answer. */
  mark: (slug: string, ref: ProblemRef, right: boolean) =>
    send<{ ref: ProblemRef; record: ProblemRecord | null }>("POST", `/api/problems/${slug}/mark`, { ref, right }),
};

/* ------------------------------------------------------------------------
   Time spent and sections seen, and the teacher's view of a student's work.
   The backend's `tracking` module has the rules.
   ------------------------------------------------------------------------ */

/** What the page counted since its last beat. */
export type StudyBeat = {
  tier: Tier;
  /** The reader's own date, YYYY-MM-DD. */
  day: string;
  /** Active seconds reading. */
  reading: number;
  /** Active seconds on each problem. */
  problems: Record<ProblemRef, number>;
  /** Ids newly seen: `opening`, or a section's id. */
  seen: string[];
};

/** Counts shared by a chapter's row and a student's totals. Times are seconds. */
type WorkCounts = {
  reading_seconds: number;
  question_seconds: number;
  /** Problems with at least one answer. */
  attempted: number;
  touched: number;
  solved: number;
  first_try: number;
  hints: number;
  answers: number;
  solutions: number;
  credit: number;
  last_active: string | null;
};

export type ChapterWorkRow = WorkCounts & {
  slug: string;
  title: string;
  tiers: Tier[];
  /** The opening and core sections seen, of those at the tiers the student opened. */
  sections_seen: number;
  sections_total: number;
  deep_seen: number;
  deep_total: number;
  percent: number;
};

type ProblemEvent = {
  ref: ProblemRef;
  tier: Tier;
  label: string;
  title: string;
};

/** One thing the student did, for the timeline. */
export type WorkEvent = { at: string; chapter_slug: string; chapter_title: string } & (
  | { kind: "read" | "worked"; day: string; seconds: number; problems: number }
  | (ProblemEvent & { kind: "started" | "marked_wrong" })
  | (ProblemEvent & { kind: "solved"; try: number | null; outcome: ProblemOutcome | null })
  | (ProblemEvent & { kind: "revealed"; part: ProblemPart; after_solving: boolean })
);

export type StudentWork = {
  totals: WorkCounts & { active_days: number };
  chapters: ChapterWorkRow[];
  /** Newest first. */
  timeline: WorkEvent[];
};

export type WorkAnswer = {
  n: number;
  answer: string | string[];
  correct: boolean | null;
  self_mark: "right" | "wrong" | null;
  at: string;
};

export type ChapterWork = ChapterWorkRow & {
  levels: {
    tier: Tier;
    reading_seconds: number;
    sections: { id: string; title: string; deep: boolean; seen_at: string | null }[];
  }[];
  days: { day: string; reading_seconds: number; question_seconds: number }[];
  problems: {
    ref: ProblemRef;
    tier: Tier;
    label: string;
    title: string;
    type: ProblemType | null;
    paper: boolean;
    seconds: number;
    opened_at: string | null;
    last_at: string | null;
    record: ProblemRecord | null;
    answers: WorkAnswer[];
  }[];
};

export const studyApi = {
  /**
   * Sends a beat with `keepalive`, so it still goes while the page closes.
   * `sendBeacon` can't carry the forgery header every write needs.
   */
  beat: (slug: string, beat: StudyBeat) =>
    fetch(`/api/study/${slug}`, {
      method: "POST",
      credentials: "same-origin",
      keepalive: true,
      headers: { "Content-Type": "application/json", "X-Requested-With": "stats" },
      body: JSON.stringify(beat),
    }),
  chapterWork: (studentId: number | string, slug: string) =>
    request<ChapterWork>(`/api/students/${studentId}/work/${slug}`),
};
