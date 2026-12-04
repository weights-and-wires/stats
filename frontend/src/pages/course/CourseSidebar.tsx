import { Link, useLocation } from "react-router-dom";

import { SidebarFrame } from "../../components/Sidebar";
import { TIER_LABEL, TierDot } from "../../components/TierSwitch";
import { chapterNumber, type StudentLesson } from "../../lib/api";
import { courseLessons, isDone, useCourse } from "./useCourse";

/**
 * The course's contents: only the chapters a student's teachers shared, by
 * class, in each class's teaching order. It takes the book sidebar's place
 * on the course pages, and links to the full book at the top.
 */
export default function CourseSidebar({
  open,
  collapsed,
  onClose,
  onCollapse,
}: {
  open: boolean;
  collapsed: boolean;
  onClose: () => void;
  onCollapse: () => void;
}) {
  const { course } = useCourse();
  const location = useLocation();
  const params = new URLSearchParams(location.search);
  const slug = /^\/course\/([^/?#]+)/.exec(location.pathname)?.[1];
  const lessons = courseLessons(course);
  const done = lessons.filter(isDone).length;
  // With no lesson in the address, the page shows the chapter's first
  // lesson, so that one is current.
  const asked = Number(params.get("lesson")) || lessons.find((lesson) => lesson.chapter_slug === slug)?.id;
  const currentLesson = lessons.find((lesson) => lesson.id === asked);
  const fullBook = slug ? `/book/${slug}${currentLesson ? `?tier=${currentLesson.tier}` : ""}` : "/book";

  return (
    <SidebarFrame
      label="Course contents"
      title="My course"
      count={`${done} of ${lessons.length} done`}
      share={lessons.length ? done / lessons.length : 0}
      open={open}
      collapsed={collapsed}
      onClose={onClose}
      onCollapse={onCollapse}
      top={
        <div className="mt-3 grid grid-cols-2 gap-1 tier-switch !grid text-[12.5px] font-medium" role="group" aria-label="Which book">
          <span className="bg-ink px-2 py-1 text-center font-mono text-[12px] text-canvas" aria-current="page">
            My course
          </span>
          <Link
            to={fullBook}
            onClick={onClose}
            className="border-l border-rule-strong px-2 py-1 text-center font-mono text-[12px] text-ink-3 transition-colors hover:text-ink"
          >
            Full book
          </Link>
        </div>
      }
    >
      <div className="min-h-0 flex-1 overflow-y-auto overscroll-contain px-2 pb-4">
        <Link
          to="/course"
          onClick={onClose}
          aria-current={location.pathname === "/course" ? "page" : undefined}
          className="mt-1 flex items-center gap-2 rounded-md px-2 py-2 text-[13px] text-ink-2 transition-colors hover:bg-[color-mix(in_oklab,var(--ink)_5%,transparent)] aria-[current=page]:font-semibold aria-[current=page]:text-ink aria-[current=page]:shadow-[inset_2px_0_0_var(--forest)] lg:py-[5px]"
        >
          Overview
        </Link>
        {course?.groups.map((group) => (
          <section key={group.class?.id ?? "shared"} className="mt-3">
            <p className="flex items-baseline gap-2 px-2 py-1">
              <span className="min-w-0 flex-1 truncate font-label text-[14px] font-semibold tracking-[0.08em] text-ink-2 [font-variant:all-small-caps]">
                {group.class?.name ?? "Shared with you"}
              </span>
              <span className="shrink-0 text-[11.5px] tabular-nums text-ink-4">
                {group.lessons.filter(isDone).length}/{group.lessons.length}
              </span>
            </p>
            <ol className="mt-px space-y-px">
              {group.lessons.map((lesson) => (
                <li key={lesson.id}>
                  <Entry lesson={lesson} current={lesson.chapter_slug === slug && lesson.id === asked} onPick={onClose} />
                </li>
              ))}
            </ol>
          </section>
        ))}
        {course && course.groups.length === 0 && (
          <p className="px-3 py-8 text-center text-[13px] leading-snug text-ink-3">
            Nothing is shared with you yet. Join a class with the code your teacher gave you.
          </p>
        )}
      </div>
    </SidebarFrame>
  );
}

function Entry({ lesson, current, onPick }: { lesson: StudentLesson; current: boolean; onPick: () => void }) {
  const done = isDone(lesson);
  const percent = done ? 100 : (lesson.progress?.percent ?? 0);
  return (
    <Link
      to={`/course/${lesson.chapter_slug}?lesson=${lesson.id}`}
      onClick={onPick}
      aria-current={current ? "page" : undefined}
      title={`${TIER_LABEL[lesson.tier]} level · ${percent}% done`}
      className={`flex items-start gap-2 rounded-md px-2 py-2 text-[13px] leading-snug transition-colors lg:py-[5px] ${
        current
          ? "font-semibold text-ink shadow-[inset_2px_0_0_var(--forest)]"
          : "text-ink-2 hover:bg-[color-mix(in_oklab,var(--ink)_5%,transparent)] hover:text-ink"
      }`}
    >
      <span className="w-5 shrink-0 pt-px text-[11.5px] tabular-nums text-ink-4">{chapterNumber(lesson.chapter_slug)}</span>
      <span className="min-w-0 flex-1">
        <span className="block">{lesson.chapter_title}</span>
        {lesson.title !== lesson.chapter_title && (
          <span className="block truncate text-[12px] font-normal text-ink-3">{lesson.title}</span>
        )}
      </span>
      <span className="mt-[5px] flex shrink-0 items-center gap-1.5">
        <TierDot tier={lesson.tier} />
        <Ring percent={percent} done={done} />
      </span>
    </Link>
  );
}

/** A lesson's progress as a small ring that fills, and a tick once it's done. */
function Ring({ percent, done }: { percent: number; done: boolean }) {
  const r = 5.25;
  const length = 2 * Math.PI * r;
  return (
    <svg width="14" height="14" viewBox="0 0 14 14" aria-hidden className="-mt-[2px]">
      {done ? (
        <>
          <circle cx="7" cy="7" r="6.5" fill="var(--good)" />
          <path d="M4.2 7.2 6.1 9 9.8 5.2" stroke="var(--canvas)" strokeWidth="1.5" fill="none" strokeLinecap="round" strokeLinejoin="round" />
        </>
      ) : (
        <>
          <circle cx="7" cy="7" r={r} stroke="var(--rule-strong)" strokeWidth="1.5" fill="none" />
          {percent > 0 && (
            <circle
              cx="7"
              cy="7"
              r={r}
              stroke="var(--good)"
              strokeWidth="1.5"
              fill="none"
              strokeDasharray={`${(length * percent) / 100} ${length}`}
              strokeLinecap="round"
              transform="rotate(-90 7 7)"
            />
          )}
        </>
      )}
    </svg>
  );
}
