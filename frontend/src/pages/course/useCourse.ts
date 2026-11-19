/**
 * The signed-in student's course, shared by every page that draws it: the
 * course's own pages and sidebar, the home page, and the marks the full book
 * puts on what a teacher shared.
 *
 * The course loads once per student and stays in memory. A page that changes
 * a lesson's progress hands the new lesson to `patchLesson`, so the sidebar's
 * ticks follow without another request.
 */

import { useCallback, useEffect, useSyncExternalStore } from "react";

import { courseApi, type Course, type StudentLesson } from "../../lib/api";
import { isApproved, useAuth } from "../../lib/auth";

type State = { userId: number | null; course: Course | null; error: unknown; loading: boolean };

let state: State = { userId: null, course: null, error: null, loading: false };
const listeners = new Set<() => void>();

function set(next: Partial<State>) {
  state = { ...state, ...next };
  listeners.forEach((listener) => listener());
}

function subscribe(listener: () => void) {
  listeners.add(listener);
  return () => listeners.delete(listener);
}

function load(userId: number) {
  set({ userId, loading: true, error: null, ...(state.userId === userId ? {} : { course: null }) });
  courseApi
    .course()
    .then((course) => state.userId === userId && set({ course, loading: false }))
    .catch((error) => state.userId === userId && set({ error, loading: false }));
}

/** Replaces one lesson in the loaded course, after the student marks progress in it. */
export function patchLesson(lesson: StudentLesson) {
  if (!state.course) return;
  set({
    course: {
      ...state.course,
      groups: state.course.groups.map((group) => ({
        ...group,
        lessons: group.lessons.map((entry) => (entry.id === lesson.id ? lesson : entry)),
      })),
    },
  });
}

/**
 * The course, for a signed-in student. Anyone else gets `enabled: false` and
 * no request is made.
 */
export function useCourse() {
  const { user, loading: authLoading } = useAuth();
  const snapshot = useSyncExternalStore(subscribe, () => state);
  const studentId = user?.role === "student" && isApproved(user) ? user.id : null;

  useEffect(() => {
    if (studentId === null) {
      if (state.userId !== null) set({ userId: null, course: null, error: null, loading: false });
      return;
    }
    if (state.userId !== studentId || (!state.course && !state.loading && !state.error)) load(studentId);
  }, [studentId]);

  const reload = useCallback(() => {
    if (studentId !== null) load(studentId);
  }, [studentId]);

  const mine = studentId !== null && snapshot.userId === studentId;
  return {
    enabled: studentId !== null,
    authLoading,
    course: mine ? snapshot.course : null,
    error: mine ? snapshot.error : null,
    loading: authLoading || (studentId !== null && (!mine || snapshot.loading) && !snapshot.course),
    reload,
  };
}

/** Every lesson in the course, in course order: by class, then the teacher's order. */
export function courseLessons(course: Course | null): StudentLesson[] {
  return course ? course.groups.flatMap((group) => group.lessons) : [];
}

/** The course's lessons for one chapter, in course order. */
export function chapterLessons(course: Course | null, slug: string): StudentLesson[] {
  return courseLessons(course).filter((lesson) => lesson.chapter_slug === slug);
}

/** A lesson finished, by the student's mark or its progress. */
export function isDone(lesson: StudentLesson): boolean {
  return lesson.done || lesson.progress?.state === "completed";
}

/**
 * How far through a set of lessons the student is: the mean of each lesson's
 * percent, with a finished lesson at 100. The course page, each lesson's row,
 * and the dashboard's `average_percent` all use this definition.
 */
export function averagePercent(lessons: StudentLesson[]): number {
  if (lessons.length === 0) return 0;
  const sum = lessons.reduce((total, lesson) => total + (isDone(lesson) ? 100 : (lesson.progress?.percent ?? 0)), 0);
  return Math.round(sum / lessons.length);
}
