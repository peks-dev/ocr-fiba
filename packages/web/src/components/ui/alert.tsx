import { CircleAlert, CircleCheck, Info, TriangleAlert } from "lucide-react";

import { cn } from "@/lib/cn";

const TONES = {
  info: { icon: Info, className: "bg-elevated text-muted" },
  success: { icon: CircleCheck, className: "bg-success-soft text-success" },
  warning: { icon: TriangleAlert, className: "bg-warning-soft text-warning" },
  danger: { icon: CircleAlert, className: "bg-danger-soft text-danger" },
} as const;

export function Alert({
  tone = "info",
  className,
  children,
  action,
}: {
  tone?: keyof typeof TONES;
  className?: string;
  children: React.ReactNode;
  action?: React.ReactNode;
}) {
  const { icon: Icon, className: toneClass } = TONES[tone];
  return (
    <div
      role={tone === "danger" ? "alert" : "status"}
      className={cn("flex flex-wrap items-center gap-x-3 gap-y-2 rounded-card px-3.5 py-3 text-sm leading-5 font-medium", toneClass, className)}
    >
      <Icon className="size-4.5 shrink-0 self-start mt-px" aria-hidden="true" />
      <div className="min-w-0 flex-1 basis-48 [overflow-wrap:anywhere]">{children}</div>
      {action}
    </div>
  );
}
