import { useQuery } from "@tanstack/react-query";

import { fetchOwnProfile } from "@/services/api/students";

export function useOwnProfile() {
  return useQuery({ queryKey: ["student", "me"], queryFn: fetchOwnProfile });
}