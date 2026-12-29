import { useQueryClient } from "@tanstack/react-query";
import { useCallback, useEffect, useMemo, useState, type ReactNode } from "react";

import * as authApi from "@/services/api/auth";
import { refreshSession, setAuthFailureHandler } from "@/services/api/client";
import { tokenStore } from "@/services/auth/tokenStore";
import type { User } from "@/types/api";

import { AuthContext, type AuthContextValue, type AuthStatus, type RegisterInput } from "./auth-context";

interface AuthState {
  status: AuthStatus;
  user: User | null;
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const queryClient = useQueryClient();
  const [state, setState] = useState<AuthState>(() => ({
    // A stored refresh token means we should try to restore the session before showing any page.
    status: tokenStore.getRefreshToken() ? "loading" : "unauthenticated",
    user: null,
  }));

  useEffect(() => {
    setAuthFailureHandler(() => {
      queryClient.clear();
      setState({ status: "unauthenticated", user: null });
    });
    return () => setAuthFailureHandler(null);
  }, [queryClient]);

  useEffect(() => {
    if (!tokenStore.getRefreshToken()) return;

    let cancelled = false;
    refreshSession()
      .then((session) => {
        if (!cancelled) setState({ status: "authenticated", user: session.user });
      })
      .catch(() => {
        tokenStore.clear();
        if (!cancelled) setState({ status: "unauthenticated", user: null });
      });

    return () => {
      cancelled = true;
    };
  }, []);

  const login = useCallback(async (identifier: string, password: string) => {
    const session = await authApi.login({ identifier, password });
    tokenStore.setTokens(session.accessToken, session.refreshToken);
    setState({ status: "authenticated", user: session.user });
    return session.user;
  }, []);

  const register = useCallback(async (input: RegisterInput) => {
    const session = await authApi.registerParent(input);
    tokenStore.setTokens(session.accessToken, session.refreshToken);
    setState({ status: "authenticated", user: session.user });
    return session.user;
  }, []);

  const logout = useCallback(async () => {
    const refreshToken = tokenStore.getRefreshToken();
    try {
      if (refreshToken) await authApi.logout(refreshToken);
    } catch {
      // The server session may already be gone; signing out locally still has to succeed.
    }
    tokenStore.clear();
    queryClient.clear();
    setState({ status: "unauthenticated", user: null });
  }, [queryClient]);

  const value = useMemo<AuthContextValue>(
    () => ({ user: state.user, status: state.status, login, register, logout }),
    [state, login, register, logout],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}