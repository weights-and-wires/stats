import { useEffect } from "react";
import { useSearchParams } from "react-router-dom";

import { safeNext } from "../../lib/auth";

/** Leave the course site through the deployed OAuth2-proxy SSO bridge. */
export default function SignIn() {
  const [params] = useSearchParams();
  const next = safeNext(
    params.get("next") ?? `${window.location.pathname}${window.location.search}${window.location.hash}`,
    "/",
  );

  useEffect(() => {
    const returnTo = new URL(next, window.location.origin);
    if (returnTo.origin !== window.location.origin) return;
    const bridge = new URL("https://auth.dotslasha.me/oauth2/start");
    bridge.searchParams.set("rd", returnTo.href);
    window.location.assign(bridge.href);
  }, [next]);

  return <p className="mx-auto mt-16 max-w-md text-center text-[14px] text-ink-3">Taking you to sign in…</p>;
}
