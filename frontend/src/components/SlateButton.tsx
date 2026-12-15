/** Where this course lives. Slate gets this as the canonical page address. */
const ORIGIN = "https://stats.dotslasha.in";

/** The Slate deep link every course uses: the course key, the lesson, and the page. */
export function slateUrl(slug: string, title: string): string {
  const params = new URLSearchParams({
    course: "stats",
    lesson: slug,
    title,
    url: `${ORIGIN}/book/${slug}`,
  });
  return `https://slate.dotslasha.in/?${params.toString()}`;
}

/** Opens this chapter in Slate, in a new tab. */
export default function SlateButton({ slug, title }: { slug: string; title: string }) {
  return (
    <a href={slateUrl(slug, title)} target="_blank" rel="noopener" className="btn btn-secondary mt-4 inline-flex">
      Learn with Slate
    </a>
  );
}
