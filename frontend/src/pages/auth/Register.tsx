import { useRef } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { GoTo, goTo } from "../../lib/otherApp";

import { Loading } from "../../components/teach/kit";
import { safeNext, useAuth } from "../../lib/auth";
import { AuthCard, AuthPage, RegisterForm, afterJoin } from "./parts";

/**
 * Creating an account on this site. A code from `?code=` joins the class or
 * lesson it names at the same time, and a new student lands in that lesson
 * rather than on an empty dashboard.
 */
export default function Register() {
  const { user, loading, available, registration } = useAuth();
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const next = safeNext(params.get("next"));
  const code = params.get("code") ?? "";
  // Set once the new account is made, so the signed-in redirect below doesn't
  // race the move into the lesson the student just joined.
  const finishing = useRef(false);

  const signinParams = new URLSearchParams();
  if (params.get("next")) signinParams.set("next", next);
  if (code) signinParams.set("code", code);
  const signinQuery = signinParams.toString();
  const signinLink = `/signin${signinQuery ? `?${signinQuery}` : ""}`;

  if (loading) return <Loading />;
  if (user && !finishing.current) return <GoTo to={next} />;

  if (!available || registration === "off") {
    return (
      <AuthPage>
        <h1 className="font-serif text-[1.9rem] font-semibold leading-tight tracking-[-0.015em] text-ink">
          Registration is closed
        </h1>
        <p className="mt-2 text-[14.5px] leading-snug text-ink-3">
          This site isn't taking new accounts. If your teacher made an account for you, sign in with it. The book stays
          open to everyone without an account.
        </p>
        <div className="mt-5 flex flex-wrap gap-2">
          <Link to={signinLink} className="btn btn-primary">
            Sign in
          </Link>
          <Link to="/" className="btn btn-ghost">
            Read the book
          </Link>
        </div>
      </AuthPage>
    );
  }

  const invite = registration === "invite";

  return (
    <AuthPage>
      <h1 className="font-serif text-[1.9rem] font-semibold leading-tight tracking-[-0.015em] text-ink">Create an account</h1>
      <p className="mt-1.5 text-[14.5px] leading-snug text-ink-3">
        {invite
          ? "You need the code your teacher gave you to create an account."
          : "An account keeps your lessons and your progress in one place. You don't need one to read the book."}
      </p>

      <AuthCard className="mt-6">
        <RegisterForm
          initialCode={code}
          requireCode={invite}
          onStart={() => {
            finishing.current = true;
          }}
          onDone={({ joined }) => {
            const { to, notice } = afterJoin(joined, next);
            goTo(navigate, to, { replace: true, state: notice ? { notice } : undefined });
          }}
        />
      </AuthCard>

      <p className="mt-5 text-center text-[14px] text-ink-3">
        Already have an account?{" "}
        <Link to={signinLink} className="font-medium text-accent underline decoration-1 underline-offset-[3px]">
          Sign in
        </Link>
      </p>
    </AuthPage>
  );
}
