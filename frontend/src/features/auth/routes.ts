import type { User } from "@/types/api";

/** Where a signed-in user lands. Teacher and admin dashboards arrive with the school features. */
export function homePathFor(user: User): string {
  if (user.roles.includes("PARENT")) return "/parent";
  if (user.roles.includes("STUDENT")) return "/student";
  return "/";
}