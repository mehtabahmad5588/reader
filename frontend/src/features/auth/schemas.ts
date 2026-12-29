import { z } from "zod";

export const usernameRule = z
  .string()
  .trim()
  .min(3, "Use at least 3 characters")
  .max(50, "Use at most 50 characters")
  .regex(/^[A-Za-z0-9._-]+$/, "Use letters, digits, dots, underscores and hyphens only");

export const passwordRule = z
  .string()
  .min(8, "Use at least 8 characters")
  .max(72, "Use at most 72 characters");

export const loginSchema = z.object({
  identifier: z.string().trim().min(1, "Enter your username or email"),
  password: z.string().min(1, "Enter your password"),
});

export const registerSchema = z
  .object({
    displayName: z.string().trim().min(1, "Enter your name").max(100, "Use at most 100 characters"),
    username: usernameRule,
    email: z.string().trim().pipe(z.email("Enter a valid email address")),
    password: passwordRule,
    confirmPassword: z.string(),
  })
  .refine((values) => values.password === values.confirmPassword, {
    message: "Passwords do not match",
    path: ["confirmPassword"],
  });

export type LoginValues = z.infer<typeof loginSchema>;
export type RegisterValues = z.infer<typeof registerSchema>;