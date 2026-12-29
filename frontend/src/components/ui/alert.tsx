import type { ComponentProps } from "react";

import { cn } from "@/lib/utils";

interface AlertProps extends ComponentProps<"div"> {
  variant?: "error" | "success" | "info";
}

const styles = {
  error: "border-red-200 bg-red-50 text-red-800",
  success: "border-emerald-200 bg-emerald-50 text-emerald-800",
  info: "border-indigo-200 bg-indigo-50 text-indigo-800",
} as const;

export function Alert({ variant = "info", className, ...props }: AlertProps) {
  return (
    <div
      role={variant === "error" ? "alert" : "status"}
      className={cn("rounded-xl border px-4 py-3 text-sm font-medium", styles[variant], className)}
      {...props}
    />
  );
}