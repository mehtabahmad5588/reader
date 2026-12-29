import { Camera, ClipboardCheck, Languages, Lightbulb, ShieldCheck, Volume2, type LucideIcon } from "lucide-react";
import { Link } from "react-router-dom";

import { Button } from "@/components/ui/button";
import { useAuth } from "@/features/auth/auth-context";
import { homePathFor } from "@/features/auth/routes";

const PLANNED_FEATURES: { icon: LucideIcon; title: string; text: string }[] = [
  { icon: Camera, title: "Photograph a page", text: "The exact textbook text is extracted and kept exactly as printed." },
  { icon: Volume2, title: "Listen", text: "Have the lesson read aloud, one paragraph at a time." },
  { icon: Lightbulb, title: "Simple explanations", text: "Hard paragraphs and difficult words explained for your grade." },
  { icon: Languages, title: "Your language", text: "Translations in Urdu, with Pashto after quality testing." },
  { icon: ClipboardCheck, title: "Practise", text: "Questions and quizzes built from your own lesson." },
  { icon: ShieldCheck, title: "Parent controlled", text: "Parents create and manage their children's accounts." },
];

export function LandingPage() {
  const { user } = useAuth();

  return (
    <div className="space-y-16">
      <section className="space-y-6 py-8 text-center sm:py-16">
        <h1 className="mx-auto max-w-3xl text-4xl font-extrabold tracking-tight text-slate-900 sm:text-5xl">
          Understand your textbook, in simple words
        </h1>
        <p className="mx-auto max-w-2xl text-lg text-slate-600">
          Take a photo of a textbook page and learn from the lesson your child already has at school, with the
          original text always kept untouched.
        </p>
        <div className="flex flex-wrap justify-center gap-3">
          {user ? (
            <Button asChild size="lg">
              <Link to={homePathFor(user)}>Go to my dashboard</Link>
            </Button>
          ) : (
            <>
              <Button asChild size="lg">
                <Link to="/register">Create a parent account</Link>
              </Button>
              <Button asChild size="lg" variant="outline">
                <Link to="/login">Sign in</Link>
              </Button>
            </>
          )}
        </div>
      </section>

      <section aria-labelledby="planned-heading" className="space-y-6">
        <h2 id="planned-heading" className="text-center text-2xl font-bold text-slate-900">
          What you will be able to do
        </h2>
        <ul className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {PLANNED_FEATURES.map(({ icon: Icon, title, text }) => (
            <li key={title} className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
              <Icon className="h-7 w-7 text-indigo-600" aria-hidden="true" />
              <h3 className="mt-3 font-bold text-slate-900">{title}</h3>
              <p className="mt-1 text-sm text-slate-600">{text}</p>
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}