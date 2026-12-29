import type { AuthResponse } from "@/types/api";

import { apiClient } from "./client";

export interface RegisterPayload {
  username: string;
  email: string;
  displayName: string;
  password: string;
}

export interface LoginPayload {
  identifier: string;
  password: string;
}

export async function registerParent(payload: RegisterPayload): Promise<AuthResponse> {
  const { data } = await apiClient.post<AuthResponse>("/auth/register", payload);
  return data;
}

export async function login(payload: LoginPayload): Promise<AuthResponse> {
  const { data } = await apiClient.post<AuthResponse>("/auth/login", payload);
  return data;
}

export async function logout(refreshToken: string): Promise<void> {
  await apiClient.post("/auth/logout", { refreshToken });
}