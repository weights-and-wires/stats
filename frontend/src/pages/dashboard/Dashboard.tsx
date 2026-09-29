import { Navigate } from "react-router-dom";

import { Failure, Loading, useLoad } from "../../components/teach/kit";
import { api } from "../../lib/api";
import { signInPath, useAuth } from "../../lib/auth";
import StudentDashboard from "./StudentDashboard";
import TeacherDashboard from "./TeacherDashboard";

/**
 * Everyone's home once signed in. The server sends a teacher's or a student's
 * dashboard, and this picks the page that draws it.
 */
export default function Dashboard() {
  const { user, loading } = useAuth();
  if (loading) return <Loading />;
  if (!user) return <Navigate to={signInPath("/dashboard")} replace />;
  return <Loaded key={user.id} />;
}

function Loaded() {
  const dashboard = useLoad(() => api.dashboard(), []);

  if (dashboard.error && !dashboard.data) return <Failure error={dashboard.error} onRetry={dashboard.reload} />;
  if (!dashboard.data) return <Loading label="Loading your dashboard…" />;
  if (dashboard.data.role === "teacher") return <TeacherDashboard data={dashboard.data} reload={dashboard.reload} />;
  return <StudentDashboard data={dashboard.data} reload={dashboard.reload} />;
}
