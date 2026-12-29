import { z } from "zod";

import { passwordRule, usernameRule } from "@/features/auth/schemas";

export const createStudentSchema = z.object({
  displayName: z.string().trim().min(1, "Enter your child's name").max(100, "Use at most 100 characters"),
  username: usernameRule,
  password: passwordRule,
  gradeLevel: z.number("Choose a grade").int().min(1, "Choose a grade").max(12, "Choose a grade"),
  preferredLanguage: z.enum(["en", "ur", "ps"], "Choose a language"),
  consentGiven: z.boolean().refine((value) => value, "Parental consent is required"),
});

export type CreateStudentValues = z.infer<typeof createStudentSchema>;