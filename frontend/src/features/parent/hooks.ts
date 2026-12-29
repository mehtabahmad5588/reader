import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { createStudent, fetchStudents } from "@/services/api/parents";

const STUDENTS_KEY = ["parent", "students"] as const;

export function useStudents() {
  return useQuery({ queryKey: STUDENTS_KEY, queryFn: fetchStudents });
}

export function useCreateStudent() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: createStudent,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: STUDENTS_KEY }),
  });
}