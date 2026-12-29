import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { Link, useNavigate } from "react-router-dom";

import { FormField } from "@/components/forms/FormField";
import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { getErrorMessage } from "@/services/api/errors";

import { useAuth } from "../auth-context";
import { homePathFor } from "../routes";
import { registerSchema, type RegisterValues } from "../schemas";

export function RegisterPage() {
  const { register: registerAccount } = useAuth();
  const navigate = useNavigate();
  const [serverError, setServerError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<RegisterValues>({ resolver: zodResolver(registerSchema) });

  const onSubmit = handleSubmit(async (values) => {
    setServerError(null);
    try {
      const user = await registerAccount({
        displayName: values.displayName,
        username: values.username,
        email: values.email,
        password: values.password,
      });
      navigate(homePathFor(user), { replace: true });
    } catch (error) {
      setServerError(getErrorMessage(error));
    }
  });

  return (
    <div className="mx-auto max-w-md">
      <Card>
        <CardHeader>
          <CardTitle>Create a parent account</CardTitle>
          <CardDescription>
            Parents sign up first, then create a safe account for each child.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={onSubmit} className="space-y-4" noValidate>
            {serverError && <Alert variant="error">{serverError}</Alert>}
            <FormField
              id="displayName"
              label="Your name"
              autoComplete="name"
              error={errors.displayName?.message}
              {...register("displayName")}
            />
            <FormField
              id="username"
              label="Username"
              autoComplete="username"
              hint="Letters, digits, dots, underscores and hyphens."
              error={errors.username?.message}
              {...register("username")}
            />
            <FormField
              id="email"
              type="email"
              label="Email"
              autoComplete="email"
              error={errors.email?.message}
              {...register("email")}
            />
            <FormField
              id="password"
              type="password"
              label="Password"
              autoComplete="new-password"
              hint="At least 8 characters."
              error={errors.password?.message}
              {...register("password")}
            />
            <FormField
              id="confirmPassword"
              type="password"
              label="Confirm password"
              autoComplete="new-password"
              error={errors.confirmPassword?.message}
              {...register("confirmPassword")}
            />
            <Button type="submit" className="w-full" disabled={isSubmitting}>
              {isSubmitting ? "Creating account..." : "Create account"}
            </Button>
          </form>
          <p className="mt-6 text-center text-sm text-slate-600">
            Already have an account?{" "}
            <Link to="/login" className="font-semibold text-indigo-700 hover:underline">
              Sign in
            </Link>
          </p>
        </CardContent>
      </Card>
    </div>
  );
}