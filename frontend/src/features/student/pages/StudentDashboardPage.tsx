import { BookOpen } from "lucide-react";

import { FullPageSpinner } from "@/components/common/FullPageSpinner";
import { Alert } from "@/components/ui/alert";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { languageLabel } from "@/lib/languages";

import { useOwnProfile } from "../hooks";

export function StudentDashboardPage() {
  const profile = useOwnProfile();

  if (profile.isPending) return <FullPageSpinner />;
  if (profile.isError) return <Alert variant="error">We could not load your profile. Please refresh the page.</Alert>;

  const student = profile.data;

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold">Hi, {student.displayName}!</h1>
        <p className="mt-1 text-slate-600">
          Grade {student.gradeLevel} · {languageLabel(student.preferredLanguage)}
        </p>
      </div>

      <Card>
        <CardHeader>
          <div className="flex items-center gap-3">
            <span className="flex h-11 w-11 items-center justify-center rounded-full bg-indigo-100 text-indigo-700">
              <BookOpen className="h-6 w-6" aria-hidden="true" />
            </span>
            <div>
              <CardTitle>Your textbooks</CardTitle>
              <CardDescription>Photograph a textbook page to read, listen and practise.</CardDescription>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          <Alert variant="info">Textbook upload is coming in the next update. Your account is ready for it.</Alert>
        </CardContent>
      </Card>
    </div>
  );
}