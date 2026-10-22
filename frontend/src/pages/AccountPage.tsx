import { Link, Navigate } from "react-router-dom";

import { Loading, Page } from "../components/teach/kit";
import { roleLabel, signInPath, useAuth } from "../lib/auth";

/**
 * The signed-in user's course identity and the central account controls.
 * Password management belongs to Authelia; this site has no local password.
 */
export default function AccountPage() {
  const { user, loading, signOut } = useAuth();

  if (loading) return <Loading />;
  if (!user) return <Navigate to={signInPath("/account")} replace />;


  return (
    <Page>
      <nav aria-label="Breadcrumb" className="text-[13px] text-ink-3">
        <Link to="/" className="hover:text-ink">
          Home
        </Link>
        <span className="mx-1.5 text-ink-4">/</span>
        <span className="text-ink-2">Account</span>
      </nav>
      <h1 className="mt-4 font-serif text-[2rem] font-semibold leading-tight tracking-[-0.015em] text-ink">Account</h1>

      <section aria-labelledby="account-details" className="mt-6 rounded-xl border border-rule bg-raise p-5">
        <h2 id="account-details" className="text-[14px] font-semibold text-ink">
          Your details
        </h2>
        <dl className="mt-3 grid grid-cols-[auto_1fr] gap-x-6 gap-y-2 text-[14px]">
          <dt className="text-ink-3">Name</dt>
          <dd className="min-w-0 break-words text-ink">{user.name || "Not set"}</dd>
          <dt className="text-ink-3">Username</dt>
          <dd className="min-w-0 break-words font-mono text-[13.5px] text-ink">{user.username || "Not set"}</dd>
          {user.email && (
            <>
              <dt className="text-ink-3">Email</dt>
              <dd className="min-w-0 break-words text-ink">{user.email}</dd>
            </>
          )}
          <dt className="text-ink-3">Role</dt>
          <dd className="text-ink">{roleLabel(user)}</dd>
        </dl>
      </section>

      <section aria-labelledby="account-password" className="mt-6 rounded-xl border border-rule bg-raise p-5">
        <h2 id="account-password" className="text-[14px] font-semibold text-ink">
          Password
        </h2>
        <p className="mt-2 text-[14px] leading-snug text-ink-3">
          Your password is managed by Authelia.{" "}
          <a
            href="https://auth.ifkash.dev/password/"
            className="font-medium text-accent underline decoration-1 underline-offset-[3px]"
          >
            Change your password
          </a>
          .
        </p>
      </section>

      <div className="mt-8 flex flex-wrap gap-2">
        <Link to="/" className="btn btn-secondary">
          Go to your dashboard
        </Link>
        <button type="button" className="btn btn-ghost" onClick={() => void signOut()}>
          Sign out
        </button>
      </div>
    </Page>
  );
}

