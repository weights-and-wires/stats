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

export type User = {
  id: number;
  username: string;
  name: string;
  email: string;
  role: Role;
  is_admin: boolean;
};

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

/** `"{tier}:{kind}:{index}"`, such as `"undergrad:homework:2"`. The index counts from 0. */
export type ProblemRef = string;

export type TierOverview = {
  minutes: number | null;
  words: number;
  sections: { id: string; title: string }[];
  demos: string[];
  questions: number;
  classwork: number;
  homework: number;
  slides: number;
};

export type ChapterOverview = {
  slug: string;
  title: string;
  part: string;
  index: number;
  question: string;
  summary: string;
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
    slides: number;
  };
  chapters: ChapterOverview[];
};

/** One slide. `body` and `notes` are chapter Markdown, mathematics and demos included. */
export type Slide = { id: string; kind: string; title: string; body: string; notes: string };

export type Deck = {
  slug: string;
  title: string;
  tier: Tier;
  slides: Slide[];
  /** Set on a lesson's deck, which is the chapter's deck as that lesson changes it. */
  lesson_id?: number;
  lesson_title?: string;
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
  /** Section ids to teach, or null for the whole tier. */
  sections: string[] | null;
  /** Problems to set, or null for every problem the tier has. */
  problems: ProblemRef[] | null;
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
  scheduled_on: string | null;
  duration_minutes: number | null;
  status: LessonStatus;
  objectives: string;
  student_notes: string;
  /** The teacher's note to this student alone. */
  note: string;
  sections: string[] | null;
  problems: ProblemRef[] | null;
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
  problems_total: number;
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
  /** Newest first, at most 30. */
  activity: ActivityItem[];
  classes: ClassSummary[];
};

export type StudentDashboard = {
  role: "student";
  /** The lesson to pick up next: the most recently opened unfinished one, else the next due. */
  continue: StudentLesson | null;
  lessons: StudentLesson[];
  classes: { id: number; name: string; teacher_name: string }[];
  stats: { assigned: number; completed: number; in_progress: number; average_percent: number };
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
  slides: (slug: string, tier: Tier) =>
    request<Deck>(`/api/chapters/${slug}/slides?tier=${encodeURIComponent(tier)}`),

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
  lessonSlides: (id: number | string) => request<Deck>(`/api/lessons/${id}/slides`),

  myLessons: () => request<StudentLesson[]>("/api/me/lessons"),
  markDone: (id: number, done: boolean) => send<StudentLesson>("PUT", `/api/lessons/${id}/progress`, { done }),

  // Accounts on this site.
  register: (body: { username: string; name: string; password: string; code?: string }) =>
    send<AuthState & { joined: JoinResult | null }>("POST", "/api/auth/register", body),
  signInLocal: (body: { username: string; password: string }) => send<AuthState>("POST", "/api/auth/signin", body),
  changePassword: (body: { current: string; new: string }) => send<void>("POST", "/api/auth/password", body),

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
  resetPassword: (id: number) => send<{ password: string }>("POST", `/api/students/${id}/reset-password`),

  // A student's own progress through a lesson.
  openedLesson: (id: number) => send<LessonProgress>("POST", `/api/lessons/${id}/opened`),
  markItem: (id: number, body: { kind: "section" | "problem"; item: string; status: "done" | ProblemStatus | null }) =>
    send<LessonProgress>("PUT", `/api/lessons/${id}/items`, body),
  slidesSeen: (id: number, seen: number) => send<LessonProgress>("PUT", `/api/lessons/${id}/slides`, { seen }),

  dashboard: () => request<Dashboard>("/api/dashboard"),
};
