import { createBrowserRouter } from "react-router-dom";

import { LoginPage } from "@/features/auth/pages/LoginPage";
import { RegisterPage } from "@/features/auth/pages/RegisterPage";
import { LandingPage } from "@/features/landing/LandingPage";
import { ParentDashboardPage } from "@/features/parent/pages/ParentDashboardPage";
import { StudentDashboardPage } from "@/features/student/pages/StudentDashboardPage";

import { PublicOnly, RequireRole } from "./guards";
import { AppLayout } from "./layouts/AppLayout";
import { NotFoundPage } from "./NotFoundPage";

export const router = createBrowserRouter([
  {
    element: <AppLayout />,
    children: [
      { path: "/", element: <LandingPage /> },
      {
        element: <PublicOnly />,
        children: [
          { path: "/login", element: <LoginPage /> },
          { path: "/register", element: <RegisterPage /> },
        ],
      },
      {
        element: <RequireRole role="PARENT" />,
        children: [{ path: "/parent", element: <ParentDashboardPage /> }],
      },
      {
        element: <RequireRole role="STUDENT" />,
        children: [{ path: "/student", element: <StudentDashboardPage /> }],
      },
      { path: "*", element: <NotFoundPage /> },
    ],
  },
]);