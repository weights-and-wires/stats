/**
 * Who is signed in, if anyone.
 *
 * Reading the book never needs an account, so a failed or missing
 * `/api/auth/me` leaves the reader exactly where they were: signed out, with
 * no sign-in button. The session itself is an HttpOnly cookie the server sets;
 * this only mirrors what the server says about it.
 */

import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";

import { api, type AuthState, type Role, type User } from "./api";

type Auth = {
  user: User | null;
  loading: boolean;
  /** Sign-in through the identity provider is set up on this server. */
  configured: boolean;
  /** The local stand-in for the identity provider is switched on. */
  devLogin: boolean;
  /** Leaves the page for the identity provider, which sends the user back to `next`. */
  signIn: (next?: string) => void;
  signOut: () => Promise<void>;
  signInAsDev: (body: { username: string; role: Role; name?: string; is_admin?: boolean }) => Promise<User | null>;
  refresh: () => Promise<User | null>;
};

const SIGNED_OUT: AuthState = { user: null, auth: { configured: false, dev_login: false, registration: "off" } };

const AuthContext = createContext<Auth | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [state, setState] = useState<AuthState>(SIGNED_OUT);
  const [loading, setLoading] = useState(true);

  const refresh = useCallback(async () => {
    try {
      const body = await api.me();
      setState(body);
      return body.user;
    } catch {
      // An older server without sign-in, or none at all: carry on signed out.
      setState(SIGNED_OUT);
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  const signIn = useCallback((next?: string) => {
    const back = next ?? `${window.location.pathname}${window.location.search}`;
    window.location.assign(`/api/auth/login?next=${encodeURIComponent(back)}`);
  }, []);

  const signOut = useCallback(async () => {
    let logoutUrl: string | null = null;
    try {
      logoutUrl = (await api.logout()).logout_url;
    } catch {
      // The session may already have gone. Either way the user is signed out here.
    }
    setState((current) => ({ ...current, user: null }));
    // The identity provider keeps its own session, so signing out of this site
    // alone would sign straight back in on the next visit.
    window.location.assign(logoutUrl ?? "/");
  }, []);

  const signInAsDev = useCallback(
    async (body: { username: string; role: Role; name?: string; is_admin?: boolean }) => {
      await api.devLogin(body);
      return refresh();
    },
    [refresh],
  );

  const value = useMemo<Auth>(
    () => ({
      user: state.user,
      loading,
      configured: state.auth.configured,
      devLogin: state.auth.dev_login,
      signIn,
      signOut,
      signInAsDev,
      refresh,
    }),
    [state, loading, signIn, signOut, signInAsDev, refresh],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): Auth {
  const value = useContext(AuthContext);
  if (!value) throw new Error("useAuth needs an AuthProvider above it.");
  return value;
}

/** How a role reads in the account menu. */
export function roleLabel(user: User): string {
  if (user.role === "teacher") return user.is_admin ? "Teacher, admin" : "Teacher";
  return "Student";
}

/** Where a user's own work lives. */
export function homeFor(user: User): string {
  return user.role === "teacher" ? "/teach" : "/learn";
}
