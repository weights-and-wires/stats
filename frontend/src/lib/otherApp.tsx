import { useEffect } from "react";
import { Navigate, type NavigateFunction, type NavigateOptions } from "react-router-dom";

/**
 * Paths served by the other app on this domain, M.Stat at /mstat/. The router
 * here can't show them, so going there means loading the page.
 */
export function isOtherApp(path: string): boolean {
  return path === "/mstat" || path.startsWith("/mstat/") || path.startsWith("/mstat?");
}

/** `navigate(to)`, or a page load when `to` belongs to the other app. */
export function goTo(navigate: NavigateFunction, to: string, options?: NavigateOptions): void {
  if (isOtherApp(to)) window.location.replace(to);
  else navigate(to, options);
}

function Leave({ to }: { to: string }) {
  useEffect(() => window.location.replace(to), [to]);
  return null;
}

/** `<Navigate replace>` that also reaches the other app. */
export function GoTo({ to }: { to: string }) {
  return isOtherApp(to) ? <Leave to={to} /> : <Navigate to={to} replace />;
}
