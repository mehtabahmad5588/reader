import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { useForm } from "react-hook-form";

import { FormField } from "@/components/forms/FormField";
import { SelectField } from "@/components/forms/SelectField";
import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { LANGUAGES } from "@/lib/languages";
import { getErrorMessage } from "@/services/api/errors";

import { useCreateStudent } from "../hooks";
import { createStudentSchema, type CreateStudentValues } from "../schemas";

const GRADES = Array.from({ length: 12 }, (_, index) => index + 1);

export function AddStudentForm() {
  const createStudent = useCreateStudent();
  const [serverError, setServerError] = useState<string | null>(null);
  const [createdUsername, setCreatedUsername] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<CreateStudentValues>({
    resolver: zodResolver(createStudentSchema),
    defaultValues: { gradeLevel: 4, preferredLanguage: "ur", consentGiven: false },
  });

  const onSubmit = handleSubmit(async (values) => {
    setServerError(null);
    setCreatedUsername(null);
    try {
      const student = await createStudent.mutateAsync(values);
      setCreatedUsername(student.username);
      reset();
    } catch (error) {
      setServerError(getErrorMessage(error));
    }
  });

  return (
    <Card>
      <CardHeader>
        <CardTitle>Add a child</CardTitle>
        <CardDescription>
          Your child signs in with the username and password you choose here. No email is needed.
        </CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={onSubmit} className="space-y-4" noValidate>
          {serverError && <Alert variant="error">{serverError}</Alert>}
          {createdUsername && (
            <Alert variant="success">
              Account created. Your child can now sign in as <strong>{createdUsername}</strong>.
            </Alert>
          )}
          <FormField
            id="child-displayName"
            label="Child's name"
            error={errors.displayName?.message}
            {...register("displayName")}
          />
          <FormField
            id="child-username"
            label="Username"
            autoComplete="off"
            hint="Letters, digits, dots, underscores and hyphens."
            error={errors.username?.message}
            {...register("username")}
          />
          <FormField
            id="child-password"
            type="password"
            label="Password"
            autoComplete="new-password"
            hint="At least 8 characters."
            error={errors.password?.message}
            {...register("password")}
          />
          <div className="grid gap-4 sm:grid-cols-2">
            <SelectField
              id="child-grade"
              label="Grade"
              error={errors.gradeLevel?.message}
              {...register("gradeLevel", { valueAsNumber: true })}
            >
              {GRADES.map((grade) => (
                <option key={grade} value={grade}>
                  Grade {grade}
                </option>
              ))}
            </SelectField>
            <SelectField
              id="child-language"
              label="Preferred language"
              error={errors.preferredLanguage?.message}
              {...register("preferredLanguage")}
            >
              {LANGUAGES.map((language) => (
                <option key={language.value} value={language.value}>
                  {language.label}
                </option>
              ))}
            </SelectField>
          </div>

          <div className="space-y-1.5">
            <label className="flex items-start gap-3 text-sm text-slate-700">
              <input
                type="checkbox"
                className="mt-1 h-5 w-5 rounded border-slate-300 accent-indigo-600"
                aria-invalid={errors.consentGiven ? true : undefined}
                {...register("consentGiven")}
              />
              <span>
                I am this child's parent or legal guardian, and I agree to create a learning account for them.
              </span>
            </label>
            {errors.consentGiven && (
              <p className="text-sm font-medium text-red-600">{errors.consentGiven.message}</p>
            )}
          </div>

          <Button type="submit" className="w-full" disabled={isSubmitting}>
            {isSubmitting ? "Creating account..." : "Create child account"}
          </Button>
        </form>
      </CardContent>
    </Card>
  );
}