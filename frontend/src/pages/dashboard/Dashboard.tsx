import { Failure, Loading, useLoad } from "../../components/teach/kit";
import { api, type Part, type Tier } from "../../lib/api";
import type { ReadMap } from "../../lib/progress";
import StudentDashboard from "./StudentDashboard";
import TeacherDashboard from "./TeacherDashboard";

/**
 * A signed-in person's home page. The server sends a teacher's or a
 * student's dashboard, and this picks the page that draws it. `parts`,
 * `read`, and `tier` are the book's contents and the reader's own place in
 * it, which live in the browser rather than on the server.
 */
export default function Dashboard({ parts, read, tier }: { parts: Part[]; read: ReadMap; tier: Tier }) {
  const dashboard = useLoad(() => api.dashboard(), []);

  if (dashboard.error && !dashboard.data) return <Failure error={dashboard.error} onRetry={dashboard.reload} />;
  if (!dashboard.data) return <Loading label="Loading your dashboard…" />;
  if (dashboard.data.role === "teacher") {
    return <TeacherDashboard data={dashboard.data} reload={dashboard.reload} parts={parts} />;
  }
  return <StudentDashboard data={dashboard.data} reload={dashboard.reload} parts={parts} read={read} tier={tier} />;
}
