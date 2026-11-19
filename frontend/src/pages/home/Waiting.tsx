import { useState } from "react";
import { Link } from "react-router-dom";

import { isApproved, useAuth } from "../../lib/auth";
import { AuthCard, AuthPage } from "../auth/parts";

/**
 * What an account sees until the teacher approves it: that it's waiting, and
 * nothing of the book. A rejected account sees that instead. Checking again
 * asks the server, and an approval reloads the page, so the book, the course,
 * and the dashboard all load fresh for the newly approved student.
 */
export default function Waiting() {
  const { user, refresh, signOut } = useAuth();
  const [checking, setChecking] = useState(false);
  const [checked, setChecked] = useState(false);
  const rejected = user?.status === "rejected";

  async function check() {
    setChecking(true);
    const fresh = await refresh();
    if (isApproved(fresh)) {
      window.location.assign("/");
      return;
    }
    setChecking(false);
    setChecked(true);
  }

  return (
    <AuthPage>
      <h1 className="font-serif text-[1.9rem] font-semibold leading-tight tracking-[-0.015em] text-ink">
        {rejected ? "Your account wasn't approved" : "Waiting for your teacher"}
      </h1>
      <p className="mt-2 text-[14.5px] leading-snug text-ink-3">
        {rejected
          ? "Your teacher hasn't given this account access to the book. If you think that's a mistake, ask them."
          : "Your account is made. Your teacher approves it, and then opens the chapters you'll read. Until then there's nothing here to see."}
      </p>

      <AuthCard className="mt-6">
        <p className="text-[13px] text-ink-3">Signed in as</p>
        <p className="mt-0.5 text-[15px] font-medium text-ink">
          {user?.name || user?.username}
          {user?.name && user.username && <span className="ml-1.5 text-[13px] font-normal text-ink-3">{user.username}</span>}
        </p>
        <div className="mt-4 flex flex-wrap gap-2">
          {!rejected && (
            <button type="button" className="btn btn-primary" onClick={() => void check()} disabled={checking}>
              {checking ? "Checking…" : "Check again"}
            </button>
          )}
          <button type="button" className="btn btn-secondary" onClick={() => void signOut()}>
            Sign out
          </button>
        </div>
        {checked && (
          <p role="status" className="mt-3 text-[13px] text-ink-3">
            Not yet. Check again once your teacher says they've approved you.
          </p>
        )}
      </AuthCard>

      <p className="mt-5 text-center text-[13.5px] text-ink-3">
        <Link to="/account" className="font-medium text-accent underline decoration-1 underline-offset-[3px]">
          Your account
        </Link>
      </p>
    </AuthPage>
  );
}
