import { createRoot } from "react-dom/client";

import Book, { type BookData, type Edition } from "./Book";
import "../index.css";
import "./book.css";

/**
 * The print layout's entry point. scripts/build-book.mjs serves the chapters
 * as `book.json` beside this page and opens it once per edition, as
 * `book.html?edition=school` and so on.
 */
async function start() {
  const edition = (new URLSearchParams(window.location.search).get("edition") ?? "complete") as Edition;
  const data = (await (await fetch("book.json")).json()) as BookData;
  createRoot(document.getElementById("book")!).render(<Book data={data} edition={edition} />);
}

start().catch((error: unknown) => {
  window.__book = { error: String(error) };
});
