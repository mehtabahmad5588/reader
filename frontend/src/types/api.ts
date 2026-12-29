export type RoleName = "STUDENT" | "PARENT" | "TEACHER" | "SCHOOL_ADMIN" | "SYSTEM_ADMIN";

export interface User {
  id: string;
  username: string;
  email: string | null;
  displayName: string;
  roles: RoleName[];
}

export interface AuthResponse {
  tokenType: string;
  accessToken: string;
  expiresInSeconds: number;
  refreshToken: string;
  user: User;
}

export interface Student {
  id: string;
  username: string;
  displayName: string;
  gradeLevel: number;
  preferredLanguage: string;
}

/** Error body returned by the backend (RFC 7807 ProblemDetail plus our "code" and "errors" fields). */
export interface ApiProblem {
  status?: number;
  detail?: string;
  code?: string;
  errors?: Record<string, string>;
}