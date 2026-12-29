import axios from "axios";

import type { ApiProblem } from "@/types/api";

export function getErrorMessage(error: unknown, fallback = "Something went wrong. Please try again."): string {
  if (axios.isAxiosError<ApiProblem>(error)) {
    if (!error.response) {
      return "Cannot reach the server. Check your connection and try again.";
    }
    const problem = error.response.data;
    const firstFieldError = problem?.errors ? Object.values(problem.errors)[0] : undefined;
    if (firstFieldError) {
      return firstFieldError;
    }
    if (problem?.detail) {
      return problem.detail;
    }
  }
  return fallback;
}