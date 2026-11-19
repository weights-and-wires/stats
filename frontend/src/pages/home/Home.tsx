import { Loading } from "../../components/teach/kit";
import type { Part, Tier, TierInfo } from "../../lib/api";
import { useAuth } from "../../lib/auth";
import type { ReadMap } from "../../lib/progress";
import Dashboard from "../dashboard/Dashboard";
import Landing from "./Landing";

/**
 * The home page at `/`. A visitor who isn't signed in gets the landing page,
 * a student gets their dashboard, and so does a teacher. The book itself
 * lives at `/book`. `App` shows a pending account the waiting page instead.
 */
export default function Home(props: {
  parts: Part[];
  tier: Tier;
  onTier: (tier: Tier) => void;
  tierInfo: TierInfo[];
  read: ReadMap;
}) {
  const { user, loading } = useAuth();
  if (loading) return <Loading />;
  if (!user) return <Landing />;
  return <Dashboard key={user.id} parts={props.parts} read={props.read} tier={props.tier} />;
}
