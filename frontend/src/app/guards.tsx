import { Navigate, Outlet, useLocation } from "react-router-dom";

import { FullPageSpinner } from "@/components/common/FullPageSpinner";
import { useAuth } from "@/features/auth/auth-context";
import { homePathFor } from "@/features/auth/routes";
import type { RoleName } from "@/types/api";

/** Only lets users with the given role through; everyone else is redirected. */
export function RequireRole({ role }: { role: RoleName }) {
  const { user, status } = useAuth();
  const location = useLocation();

  if (status === "loading") return <FullPageSpinner />;
  if (!user) return <Navigate to="/login" replace state={{ from: location }} />;
  if (!user.roles.includes(role)) return <Navigate to={homePathFor(user)} replace />;
  return <Outlet />;
}

/** Login and register pages are pointless for someone who is already signed in. */
export function PublicOnly() {
  const { user, status } = useAuth();

  if (status === "loading") return <FullPageSpinner />;
  if (user) return <Navigate to={homePathFor(user)} replace />;
  return <Outlet />;
}