import { createContext, useContext } from "react";

import type { User } from "@/types/api";

export type AuthStatus = "loading" | "authenticated" | "unauthenticated";

export interface RegisterInput {
  username: string;
  email: string;
  displayName: string;
  password: string;
}

export interface AuthContextValue {
  user: User | null;
  status: AuthStatus;
  login: (identifier: string, password: string) => Promise<User>;
  register: (input: RegisterInput) => Promise<User>;
  logout: () => Promise<void>;
}

export const AuthContext = createContext<AuthContextValue | null>(null);

export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used inside <AuthProvider>");
  }
  return context;
}