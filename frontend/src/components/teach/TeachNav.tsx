/**
 * The row of links across the top of every teacher page, so the dashboard,
 * the teaching book, the lessons, the students, and the library are one tap
 * apart on a phone as well as on a desktop.
 */

import { Link, useLocation } from "react-router-dom";

const LINKS = [
  { to: "/", label: "Home" },
  { to: "/teach/book", label: "Teaching book" },
  { to: "/teach", label: "Lessons" },
  { to: "/teach/students", label: "Students" },
  { to: "/teach?tab=classes", label: "Classes" },
  { to: "/teach?tab=library", label: "Library" },
  { to: "/lectures", label: "Lectures" },
];

export default function TeachNav() {
  const location = useLocation();
  const tab = new URLSearchParams(location.search).get("tab");

  function active(to: string): boolean {
    const [path, query] = to.split("?");
    if (path === "/teach") {
      if (query) return location.pathname === "/teach" && `tab=${tab}` === query;
      return (location.pathname === "/teach" && !tab) || location.pathname.startsWith("/teach/lessons");
    }
    if (path === "/teach/students") return location.pathname.startsWith("/teach/students");
    if (path === "/teach/book") return location.pathname.startsWith("/teach/book");
    return location.pathname === path;
  }

  return (
    <nav aria-label="Teaching" className="-mx-1 mb-5 flex gap-0.5 overflow-x-auto [scrollbar-width:none]">
      {LINKS.map((link) => {
        const on = active(link.to) || (link.label === "Classes" && location.pathname.startsWith("/teach/classes"));
        return (
          <Link
            key={link.to}
            to={link.to}
            aria-current={on ? "page" : undefined}
            className={`shrink-0 rounded-md px-2.5 py-1.5 text-[13px] font-medium transition-colors ${
              on ? "bg-[color-mix(in_oklab,var(--ink)_7%,transparent)] text-ink" : "text-ink-3 hover:text-ink"
            }`}
          >
            {link.label}
          </Link>
        );
      })}
    </nav>
  );
}
