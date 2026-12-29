import { GraduationCap } from "lucide-react";
import { Link, Outlet, useNavigate } from "react-router-dom";

import { Button } from "@/components/ui/button";
import { useAuth } from "@/features/auth/auth-context";
import { homePathFor } from "@/features/auth/routes";

export function AppLayout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  async function handleLogout() {
    await logout();
    navigate("/", { replace: true });
  }

  return (
    <div className="flex min-h-screen flex-col">
      <a
        href="#main"
        className="sr-only rounded-lg bg-white px-4 py-2 font-semibold focus:not-sr-only focus:absolute focus:left-4 focus:top-4"
      >
        Skip to content
      </a>

      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3 px-4 py-3">
          <Link to={user ? homePathFor(user) : "/"} className="flex items-center gap-2 text-lg font-extrabold text-indigo-700">
            <GraduationCap className="h-6 w-6" aria-hidden="true" />
            Textbook Learning Assistant
          </Link>

          <nav aria-label="Account" className="flex items-center gap-2">
            {user ? (
              <>
                <span className="hidden text-sm font-medium text-slate-700 sm:inline">{user.displayName}</span>
                <Button variant="outline" size="sm" onClick={() => void handleLogout()}>
                  Sign out
                </Button>
              </>
            ) : (
              <>
                <Button asChild variant="ghost" size="sm">
                  <Link to="/login">Sign in</Link>
                </Button>
                <Button asChild size="sm">
                  <Link to="/register">Sign up</Link>
                </Button>
              </>
            )}
          </nav>
        </div>
      </header>

      <main id="main" className="mx-auto w-full max-w-6xl flex-1 px-4 py-8">
        <Outlet />
      </main>

      <footer className="border-t border-slate-200 bg-white py-4 text-center text-sm text-slate-500">
        Textbook Learning Assistant
      </footer>
    </div>
  );
}