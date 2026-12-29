import type { Student } from "@/types/api";

import { apiClient } from "./client";

export async function fetchOwnProfile(): Promise<Student> {
  const { data } = await apiClient.get<Student>("/students/me");
  return data;
}