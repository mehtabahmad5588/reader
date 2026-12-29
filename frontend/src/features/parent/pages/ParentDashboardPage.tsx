import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { FullPageSpinner } from "@/components/common/FullPageSpinner";
import { Alert } from "@/components/ui/alert";
import { useAuth } from "@/features/auth/auth-context";
import { languageLabel } from "@/lib/languages";

import { AddStudentForm } from "../components/AddStudentForm";
import { useStudents } from "../hooks";

export function ParentDashboardPage() {
  const { user } = useAuth();
  const students = useStudents();

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold">Hello, {user?.displayName}</h1>
        <p className="mt-1 text-slate-600">Manage your children's learning accounts.</p>
      </div>

      <div className="grid items-start gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Your children</CardTitle>
            <CardDescription>Accounts you have created and manage.</CardDescription>
          </CardHeader>
          <CardContent>
            {students.isPending && <FullPageSpinner />}

            {students.isError && (
              <div className="space-y-3">
                <Alert variant="error">We could not load your children's accounts.</Alert>
                <Button variant="outline" size="sm" onClick={() => void students.refetch()}>
                  Try again
                </Button>
              </div>
            )}

            {students.isSuccess && students.data.length === 0 && (
              <p className="text-slate-600">
                No children yet. Add your first child using the form to get started.
              </p>
            )}

            {students.isSuccess && students.data.length > 0 && (
              <ul className="divide-y divide-slate-100">
                {students.data.map((student) => (
                  <li key={student.id} className="flex items-center gap-4 py-3">
                    <span
                      className="flex h-11 w-11 shrink-0 items-center justify-center rounded-full bg-indigo-100 text-lg font-bold text-indigo-700"
                      aria-hidden="true"
                    >
                      {student.displayName.charAt(0).toUpperCase()}
                    </span>
                    <div>
                      <p className="font-semibold text-slate-900">{student.displayName}</p>
                      <p className="text-sm text-slate-600">
                        @{student.username} · Grade {student.gradeLevel} · {languageLabel(student.preferredLanguage)}
                      </p>
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </CardContent>
        </Card>

        <AddStudentForm />
      </div>
    </div>
  );
}