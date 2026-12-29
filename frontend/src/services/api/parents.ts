import type { Student } from "@/types/api";

import { apiClient } from "./client";

export interface CreateStudentPayload {
  username: string;
  password: string;
  displayName: string;
  gradeLevel: number;
  preferredLanguage: string;
  consentGiven: boolean;
}

export async function fetchStudents(): Promise<Student[]> {
  const { data } = await apiClient.get<Student[]>("/parents/me/students");
  return data;
}

export async function createStudent(payload: CreateStudentPayload): Promise<Student> {
  const { data } = await apiClient.post<Student>("/parents/me/students", payload);
  return data;
}