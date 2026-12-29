import { LoaderCircle } from "lucide-react";

export function FullPageSpinner() {
  return (
    <div className="flex min-h-[50vh] items-center justify-center" role="status" aria-live="polite">
      <LoaderCircle className="h-8 w-8 animate-spin text-indigo-600" aria-hidden="true" />
      <span className="sr-only">Loading</span>
    </div>
  );
}