import { StrictMode, Suspense, lazy } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Route, Routes } from "react-router-dom";

import App from "./App";
import { AuthProvider } from "./lib/auth";
import "./index.css";

// The presenter takes the whole window, so it sits outside the reader's
// header and contents. It loads only when someone opens a deck.
const Presenter = lazy(() => import("./pages/Presenter"));
// Present mode walks a lesson's whole selection: slides, sections, and
// problems. It takes the whole window too.
const PresentLesson = lazy(() => import("./pages/teach/book/PresentLesson"));

function Presenting({ source }: { source: "chapter" | "teacher" | "student" }) {
  return (
    <Suspense fallback={<div className="h-full bg-canvas" aria-busy="true" />}>
      <Presenter source={source} />
    </Suspense>
  );
}

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          <Route path="/slides/:slug/:tier" element={<Presenting source="chapter" />} />
          <Route path="/teach/lessons/:id/present" element={<Presenting source="teacher" />} />
          <Route path="/learn/lessons/:id/slides" element={<Presenting source="student" />} />
          <Route
            path="/teach/present/:lessonId"
            element={
              <Suspense fallback={<div className="h-full bg-canvas" aria-busy="true" />}>
                <PresentLesson />
              </Suspense>
            }
          />
          <Route path="*" element={<App />} />
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  </StrictMode>,
);
