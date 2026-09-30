import { defineConfig, type Plugin } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

// Node's own types are not installed for one environment variable.
declare const process: { env: Record<string, string | undefined> };

/**
 * The web book lives at /book, and the print layout's entry is book.html
 * beside index.html, so the dev server would answer /book with the print
 * layout. This sends a page request under /book to the app instead. The
 * production build has no book.html, so it needs nothing like this.
 */
function bookRoute(): Plugin {
  return {
    name: "stats-book-route",
    configureServer(server) {
      server.middlewares.use((req, _res, next) => {
        if (req.url && /^\/book(\/|\?|$)/.test(req.url) && req.headers.accept?.includes("text/html")) {
          req.url = "/index.html";
        }
        next();
      });
    },
  };
}

export default defineConfig({
  plugins: [react(), tailwindcss(), bookRoute()],
  server: {
    port: 5173,
    proxy: {
      // API_TARGET points the dev server at a backend on another port. The
      // PDF editions come through here too, at /api/book/FILE, because /book
      // is the web book's own route.
      "/api": { target: process.env.API_TARGET ?? "http://127.0.0.1:8000", changeOrigin: true },
    },
  },
  build: { outDir: "dist" },
});
