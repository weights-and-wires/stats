import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import { useNavigate } from "react-router-dom";

import { api, type AuthState, type User } from "./api";

type Auth = {
  user: User | null;
  loading: boolean;
  available: boolean;
  signIn: (next?: string) => void;
  signInWithProvider: (next?: string) => void;
  signOut: () => Promise<void>;
  refresh: () => Promise<User | null>;
};

const SIGNED_OUT: AuthState = { user: null };
const AuthContext = createContext<Auth | null>(null);
const LOCAL_SIGN_OUT_KEY = "stats.auth.local-sign-out";

function hasLocalSignOut(): boolean {
  try {
    return window.sessionStorage.getItem(LOCAL_SIGN_OUT_KEY) === "1";
  } catch {
    return false;
  }
}

function clearLocalSignOut(): void {
  try {
    window.sessionStorage.removeItem(LOCAL_SIGN_OUT_KEY);
  } catch {
    // Storage may be unavailable in privacy-restricted contexts.
  }
}

function markLocalSignOut(): void {
  try {
    window.sessionStorage.setItem(LOCAL_SIGN_OUT_KEY, "1");
  } catch {
    // Storage may be unavailable in privacy-restricted contexts.
  }
}


export function safeNext(raw: string | null | undefined, fallback = "/"): string {
  if (
    !raw ||
    raw.length > 2048 ||
    !raw.startsWith("/") ||
    raw.startsWith("//") ||
    raw.startsWith("/\\") ||
    /^\/(signin|register)(\/|\?|#|$)/.test(raw) ||
    /[\\\u0000-\u001f\u007f]/.test(raw)
  ) return fallback;
  try {
    const target = new URL(raw, window.location.origin);
    return target.origin === window.location.origin ? `${target.pathname}${target.search}${target.hash}` : fallback;
  } catch {
    return fallback;
  }
}

function signInUrl(next?: string): string {
  const target = new URL(safeNext(next ?? `${window.location.pathname}${window.location.search}${window.location.hash}`, "/"), window.location.origin);
  const bridge = new URL("https://auth.dotslasha.me/oauth2/start");
  bridge.searchParams.set("rd", target.href);
  return bridge.href;
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [state, setState] = useState<AuthState>(SIGNED_OUT);
  const [available, setAvailable] = useState(false);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  const refresh = useCallback(async () => {
    if (hasLocalSignOut()) {
      setState(SIGNED_OUT);
      setAvailable(true);
      setLoading(false);
      return null;
    }
    try {
      const body = await api.me();
      setState(body);
      setAvailable(true);
      return body.user;
    } catch {
      setState(SIGNED_OUT);
      setAvailable(true);
      return null;
    } finally {
      setLoading(false);
    }
  }, []);


  useEffect(() => { void refresh(); }, [refresh]);

  const signIn = useCallback((next?: string) => {
    clearLocalSignOut();
    navigate(`/signin?next=${encodeURIComponent(safeNext(next ?? `${window.location.pathname}${window.location.search}${window.location.hash}`, "/"))}`);
  }, [navigate]);
  const signInWithProvider = useCallback((next?: string) => {
    clearLocalSignOut();
    window.location.assign(signInUrl(next));
  }, []);

  const signOut = useCallback(async () => {
    // This ends the app's OAuth2-proxy session only; the central Authelia session is untouched.
    markLocalSignOut();
    setState(SIGNED_OUT);
    setAvailable(true);
    setLoading(false);
    const returnTo = new URL("/", window.location.origin);
    const bridge = new URL("https://auth.dotslasha.me/oauth2/sign_out");
    bridge.searchParams.set("rd", returnTo.href);
    window.location.assign(bridge.href);
  }, []);

  const value = useMemo<Auth>(() => ({
    user: state.user,
    loading,
    available,
    signIn,
    signInWithProvider,
    signOut,
    refresh,
  }), [state, loading, available, signIn, signInWithProvider, signOut, refresh]);

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): Auth {
  const value = useContext(AuthContext);
  if (value === null) throw new Error("useAuth must be used inside AuthProvider");
  return value;
}

export function roleLabel(user: User): string {
  return user.is_admin ? "Admin" : user.role === "teacher" ? "Teacher" : "Student";
}

export function homeFor(_user: User): string {
  return "/";
}

export function signInPath(next?: string): string {
  return `/signin?next=${encodeURIComponent(safeNext(next, "/"))}`;
}
