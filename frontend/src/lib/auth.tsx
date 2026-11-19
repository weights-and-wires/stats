/**
 * Who is signed in, if anyone.
 *
 * Reading the book never needs an account, so a failed or missing
 * `/api/auth/me` leaves the reader exactly where they were: signed out. The
 * session itself is an HttpOnly cookie the server sets; this only mirrors what
 * the server says about it.
 *
 * There are two ways in. Students, and anyone else, use an account on this
 * site with a username and password. The teacher signs in through the
 * identity provider, which leaves the page and comes back through
 * `/api/auth/callback`.
 *
 * A teacher can also view the site as one of their students. The server then
 * answers `/api/auth/me` with the student, naming the teacher as its
 * `impersonator`, and refuses every write until the teacher goes back.
 */

import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import { useNavigate } from "react-router-dom";

import { api, type AuthState, type JoinResult, type Registration, type Role, type User } from "./api";

type Auth = {
  user: User | null;
  loading: boolean;
  /** The server answered `/api/auth/me`, so it has accounts at all. */
  available: boolean;
  /** Sign-in through the identity provider is set up on this server. */
  configured: boolean;
  /** The local stand-in for the identity provider is switched on. */
  devLogin: boolean;
  /** Who may create an account on this site. */
  registration: Registration;
  /** Opens the sign-in page, which sends the user back to `next` afterwards. */
  signIn: (next?: string) => void;
  /** Leaves the page for the identity provider, which sends the user back to `next`. */
  signInWithProvider: (next?: string) => void;
  signInLocal: (body: { username: string; password: string }) => Promise<User | null>;
  register: (body: {
    username: string;
    name: string;
    password: string;
    code?: string;
  }) => Promise<{ user: User | null; joined: JoinResult | null }>;
  signOut: () => Promise<void>;
  signInAsDev: (body: { username: string; role: Role; name?: string; is_admin?: boolean }) => Promise<User | null>;
  refresh: () => Promise<User | null>;
  /** Views the site as one of the teacher's students, read-only, from their home page. */
  impersonate: (studentId: number) => Promise<void>;
  /** Goes back to the teacher's own account, on the page of the student they were viewing as. */
  stopImpersonating: () => Promise<void>;
};

const SIGNED_OUT: AuthState = { user: null, auth: { configured: false, dev_login: false, registration: "off" } };

const AuthContext = createContext<Auth | null>(null);

/**
 * A `next` from the address bar, kept only when it's a path on this site. The
 * auth pages themselves are never a destination, so signing in can't loop.
 */
export function safeNext(raw: string | null | undefined, fallback = "/"): string {
  if (!raw || !raw.startsWith("/") || raw.startsWith("//") || raw.startsWith("/\\")) return fallback;
  if (/^\/(signin|register)(\/|\?|#|$)/.test(raw)) return fallback;
  return raw;
}

/** The current address, as a `next` for the sign-in page. */
function here(): string {
  return `${window.location.pathname}${window.location.search}`;
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [state, setState] = useState<AuthState>(SIGNED_OUT);
  const [available, setAvailable] = useState(false);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  const accept = useCallback((body: AuthState) => {
    // A server from before local accounts sends no `registration`.
    setState({ user: body.user, auth: { ...body.auth, registration: body.auth?.registration ?? "off" } });
    setAvailable(true);
  }, []);

  const refresh = useCallback(async () => {
    try {
      const body = await api.me();
      accept(body);
      return body.user;
    } catch {
      // An older server without sign-in, or none at all: carry on signed out.
      setState(SIGNED_OUT);
      setAvailable(false);
      return null;
    } finally {
      setLoading(false);
    }
  }, [accept]);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  const signIn = useCallback(
    (next?: string) => {
      navigate(`/signin?next=${encodeURIComponent(safeNext(next ?? here(), "/"))}`);
    },
    [navigate],
  );

  const signInWithProvider = useCallback((next?: string) => {
    window.location.assign(`/api/auth/login?next=${encodeURIComponent(safeNext(next, "/"))}`);
  }, []);

  const signInLocal = useCallback(
    async (body: { username: string; password: string }) => {
      const result = await api.signInLocal(body);
      accept(result);
      return result.user;
    },
    [accept],
  );

  const register = useCallback(
    async (body: { username: string; name: string; password: string; code?: string }) => {
      const { joined, ...result } = await api.register(body);
      accept(result);
      return { user: result.user, joined: joined ?? null };
    },
    [accept],
  );

  const signOut = useCallback(async () => {
    try {
      await api.logout();
    } catch {
      // The session may already have gone. Either way the user is signed out here.
    }
    // Sign-out is local only: the identity provider's portal can't send the
    // browser back here, so leaving for it would strand the teacher there.
    setState((current) => ({ ...current, user: null }));
    navigate("/", { replace: true });
  }, [navigate]);

  const signInAsDev = useCallback(
    async (body: { username: string; role: Role; name?: string; is_admin?: boolean }) => {
      await api.devLogin(body);
      return refresh();
    },
    [refresh],
  );

  const impersonate = useCallback(
    async (studentId: number) => {
      accept(await api.impersonate(studentId));
      navigate("/");
    },
    [accept, navigate],
  );

  const viewedId = state.user?.impersonator ? state.user.id : null;
  const stopImpersonating = useCallback(async () => {
    accept(await api.stopImpersonating());
    navigate(viewedId ? `/teach/students/${viewedId}` : "/teach/students");
  }, [accept, navigate, viewedId]);

  const value = useMemo<Auth>(
    () => ({
      user: state.user,
      loading,
      available,
      configured: state.auth.configured,
      devLogin: state.auth.dev_login,
      registration: state.auth.registration,
      signIn,
      signInWithProvider,
      signInLocal,
      register,
      signOut,
      signInAsDev,
      refresh,
      impersonate,
      stopImpersonating,
    }),
    [
      state,
      loading,
      available,
      signIn,
      signInWithProvider,
      signInLocal,
      register,
      signOut,
      signInAsDev,
      refresh,
      impersonate,
      stopImpersonating,
    ],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): Auth {
  const value = useContext(AuthContext);
  if (!value) throw new Error("useAuth needs an AuthProvider above it.");
  return value;
}

/**
 * Whether a teacher has approved this account, so it may see the book. A
 * server from before approval sends no status, and everyone was approved then.
 */
export function isApproved(user: User | null): boolean {
  return !!user && (user.role === "teacher" || (user.status ?? "approved") === "approved");
}

/** How a role reads in the account menu. */
export function roleLabel(user: User): string {
  if (user.role === "teacher") return user.is_admin ? "Teacher, admin" : "Teacher";
  return "Student";
}

/** Where a user's own work starts: the home page, which is their dashboard. */
export function homeFor(_user: User): string {
  return "/";
}

/** The sign-in page's address, coming back to `next` afterwards. */
export function signInPath(next?: string): string {
  return `/signin?next=${encodeURIComponent(safeNext(next, "/"))}`;
}
