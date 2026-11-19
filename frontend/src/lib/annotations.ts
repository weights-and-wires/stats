/**
 * A reader's own highlights, underlines, and notes, as the server keeps them.
 *
 * Every call is answered for the signed-in account only: the server never
 * lists or changes anyone else's, whoever asks.
 */

import { request, send, type Tier } from "./api";
import type { Selector } from "./anchoring";

export const ANNOTATION_COLORS = ["yellow", "green", "blue", "pink", "orange"] as const;
export type AnnotationColor = (typeof ANNOTATION_COLORS)[number];
export type AnnotationStyle = "highlight" | "underline";

export const COLOR_LABEL: Record<AnnotationColor, string> = {
  yellow: "Yellow",
  green: "Green",
  blue: "Blue",
  pink: "Pink",
  orange: "Orange",
};

export type Annotation = Selector & {
  id: number;
  chapter_slug: string;
  tier: Tier;
  color: AnnotationColor;
  style: AnnotationStyle;
  note: string;
  created_at: string;
  updated_at: string;
};

export type AnnotationEdit = Partial<Pick<Annotation, "color" | "style" | "note">> & Partial<Selector>;

/** The longest note the server keeps. */
export const NOTE_MAX = 5000;

export const annotationApi = {
  list: (slug: string, tier: Tier) =>
    request<{ annotations: Annotation[] }>(
      `/api/annotations?chapter=${encodeURIComponent(slug)}&tier=${encodeURIComponent(tier)}`,
    ),
  create: (body: Selector & { chapter_slug: string; tier: Tier; color: AnnotationColor; style: AnnotationStyle; note?: string }) =>
    send<Annotation>("POST", "/api/annotations", body),
  update: (id: number, body: AnnotationEdit) => send<Annotation>("PATCH", `/api/annotations/${id}`, body),
  remove: (id: number) => send<void>("DELETE", `/api/annotations/${id}`),
};
