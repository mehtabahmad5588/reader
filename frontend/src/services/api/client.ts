import axios, { type InternalAxiosRequestConfig } from "axios";

import { tokenStore } from "@/services/auth/tokenStore";
import type { AuthResponse } from "@/types/api";

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL as string | undefined) ?? "/api/v1";

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: { "Content-Type": "application/json" },
});

let authFailureHandler: (() => void) | null = null;

/** Called when the session can no longer be renewed, so the UI can drop the signed-in state. */
export function setAuthFailureHandler(handler: (() => void) | null): void {
  authFailureHandler = handler;
}

let refreshInFlight: Promise<AuthResponse> | null = null;

/**
 * Exchanges the stored refresh token for a new session. Refresh tokens rotate and are single-use, so every
 * caller must share one in-flight request; a second parallel call would look like token theft to the server.
 */
export function refreshSession(): Promise<AuthResponse> {
  const refreshToken = tokenStore.getRefreshToken();
  if (!refreshToken) {
    return Promise.reject(new Error("No refresh token"));
  }

  refreshInFlight ??= axios
    .post<AuthResponse>(`${API_BASE_URL}/auth/refresh`, { refreshToken })
    .then((response) => {
      tokenStore.setTokens(response.data.accessToken, response.data.refreshToken);
      return response.data;
    })
    .finally(() => {
      refreshInFlight = null;
    });

  return refreshInFlight;
}

apiClient.interceptors.request.use((config) => {
  const token = tokenStore.getAccessToken();
  if (token) {
    config.headers.set("Authorization", `Bearer ${token}`);
  }
  return config;
});

type RetriableRequest = InternalAxiosRequestConfig & { _retried?: boolean };

apiClient.interceptors.response.use(
  (response) => response,
  async (error: unknown) => {
    if (!axios.isAxiosError(error) || error.response?.status !== 401 || !error.config) {
      return Promise.reject(error);
    }

    const request = error.config as RetriableRequest;
    const isAuthEndpoint = request.url?.startsWith("/auth/") ?? false;
    if (request._retried || isAuthEndpoint) {
      return Promise.reject(error);
    }

    request._retried = true;

    // Another request may already have renewed the session while this one was in flight.
    const currentToken = tokenStore.getAccessToken();
    if (currentToken && request.headers.get("Authorization") !== `Bearer ${currentToken}`) {
      request.headers.set("Authorization", `Bearer ${currentToken}`);
      return apiClient(request);
    }

    try {
      const session = await refreshSession();
      request.headers.set("Authorization", `Bearer ${session.accessToken}`);
      return apiClient(request);
    } catch {
      tokenStore.clear();
      authFailureHandler?.();
      return Promise.reject(error);
    }
  },
);