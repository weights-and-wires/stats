import { useRef, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";

import { TIER_LABEL } from "../../components/TierSwitch";
import { ErrorLine, Loading, errorMessage, useLoad } from "../../components/teach/kit";
import { ApiError, api, type JoinPreview } from "../../lib/api";
import { useAuth } from "../../lib/auth";
import { AuthCard, AuthPage, RegisterForm, afterJoin, cleanCode } from "./parts";

/**
 * The page behind a link a teacher shares, `/join/CODE`. It says who invited
 * the visitor to what, then gets them in with the fewest steps: one button
 * for a signed-in student, a short sign-up form with the code attached for
 * everyone else.
 */
export default function Join() {
  const { code: raw = "" } = useParams();
  const code = cleanCode(raw);
  const preview = useLoad(() => api.joinPreview(code), [code]);

  if (preview.error && !preview.data) {
    const unknown = preview.error instanceof ApiError && preview.error.status === 404;
    return (
      <AuthPage>
        <h1 className="font-serif text-[1.9rem] font-semibold leading-tight tracking-[-0.015em] text-ink">
          {unknown ? "That code doesn't work" : "Couldn't open the invitation"}
        </h1>
        <p className="mt-2 text-[14.5px] leading-snug text-ink-3">
          {unknown ? (
            <>
              No class or lesson has the code <span className="font-mono font-semibold text-ink-2">{code}</span>. It may
              have been replaced with a new one. Ask your teacher for the link again.
            </>
          ) : (
            errorMessage(preview.error)
          )}
        </p>
        <div className="mt-5 flex flex-wrap gap-2">
          {!unknown && (
            <button type="button" className="btn btn-primary" onClick={preview.reload}>
              Try again
            </button>
          )}
          <Link to="/dashboard" className={unknown ? "btn btn-primary" : "btn btn-secondary"}>
            Go to your dashboard
          </Link>
          <Link to="/" className="btn btn-ghost">
            Read the book
          </Link>
        </div>
      </AuthPage>
    );
  }
  if (!preview.data) return <Loading label="Opening the invitation…" />;
  return <Invitation preview={preview.data} code={code} />;
}

function Invitation({ preview, code }: { preview: JoinPreview; code: string }) {
  const { user, loading, registration } = useAuth();
  const navigate = useNavigate();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);
  const [pending, setPending] = useState(false);
  const finishing = useRef(false);

  async function join() {
    setBusy(true);
    setError(null);
    try {
      const result = await api.join(code);
      if (result.kind === "lesson" && result.pending) {
        setPending(true);
        setBusy(false);
        return;
      }
      const { to, notice } = afterJoin(result);
      navigate(to, { replace: true, state: notice ? { notice } : undefined });
    } catch (caught) {
      setError(caught);
      setBusy(false);
    }
  }

  const meta = [
    preview.kind === "lesson" ? "Lesson" : "Class",
    preview.chapter_title && preview.chapter_title !== preview.title ? `Chapter: ${preview.chapter_title}` : null,
    preview.tier ? `${TIER_LABEL[preview.tier]} level` : null,
    preview.kind === "lesson" && preview.class_name ? preview.class_name : null,
  ].filter(Boolean);

  const signinLink = `/signin?next=${encodeURIComponent(`/join/${code}`)}`;

  return (
    <AuthPage>
      <p className="text-[14px] text-ink-3">{preview.teacher_name || "Your teacher"} invited you to:</p>
      <h1 className="mt-1 font-serif text-[1.9rem] font-semibold leading-tight tracking-[-0.015em] text-ink text-balance">
        {preview.title}
      </h1>
      <p className="mt-1.5 text-[13.5px] text-ink-3">{meta.join(" · ")}</p>

      {loading ? (
        <Loading />
      ) : user && user.role === "teacher" ? (
        <AuthCard className="mt-6">
          <p className="text-[14px] leading-snug text-ink-2">
            This is the link your students open to join. Teachers can't join, so there's nothing to do here.
          </p>
          <Link to="/dashboard" className="btn btn-secondary mt-4">
            Go to your dashboard
          </Link>
        </AuthCard>
      ) : user && !finishing.current ? (
        <AuthCard className="mt-6">
          {pending ? (
            <>
              <p className="text-[14px] font-semibold text-ink">You've joined</p>
              <p className="mt-1 text-[14px] leading-snug text-ink-3">
                Your teacher hasn't published this lesson yet. It appears on your dashboard as soon as they do.
              </p>
              <Link to="/dashboard" className="btn btn-primary mt-4 w-full">
                Go to your dashboard
              </Link>
            </>
          ) : (
            <>
              <p className="text-[14px] leading-snug text-ink-2">
                You're signed in as <span className="font-semibold text-ink">{user.name || user.username}</span>.
              </p>
              <button type="button" className="btn btn-primary mt-4 w-full" onClick={join} disabled={busy}>
                {busy ? "Joining…" : preview.kind === "lesson" ? "Join the lesson" : "Join the class"}
              </button>
              <div className="mt-2" aria-live="polite">
                <ErrorLine error={error} />
              </div>
            </>
          )}
        </AuthCard>
      ) : registration === "off" ? (
        <AuthCard className="mt-6">
          <p className="text-[14px] leading-snug text-ink-2">Sign in to join. This site isn't taking new accounts.</p>
          <Link to={signinLink} className="btn btn-primary mt-4 w-full">
            Sign in
          </Link>
        </AuthCard>
      ) : (
        <>
          <AuthCard className="mt-6">
            <p className="mb-4 text-[14px] font-semibold text-ink">Create an account to join</p>
            <RegisterForm
              initialCode={code}
              fixedCode
              submitLabel="Create account and join"
              onStart={() => {
                finishing.current = true;
              }}
              onDone={({ joined }) => {
                const { to, notice } = afterJoin(joined);
                navigate(to, { replace: true, state: notice ? { notice } : undefined });
              }}
            />
          </AuthCard>
          <p className="mt-5 text-center text-[14px] text-ink-3">
            <Link to={signinLink} className="font-medium text-accent underline decoration-1 underline-offset-[3px]">
              I already have an account
            </Link>
          </p>
        </>
      )}
    </AuthPage>
  );
}
