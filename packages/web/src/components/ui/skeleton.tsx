import { cn } from "@/lib/cn";

import { Card } from "./card";

export function Skeleton({ className }: { className?: string }) {
  return <div aria-hidden="true" className={cn("animate-pulse rounded-field bg-border", className)} />;
}

// Placeholder for a panel that is still booting. `label` is announced, not shown.
export function PanelSkeleton({ label, rows = 3 }: { label: string; rows?: number }) {
  return (
    <Card className="p-5 sm:p-6" aria-busy="true">
      <span className="sr-only" role="status">
        {label}
      </span>
      <Skeleton className="h-6 w-48" />
      <Skeleton className="mt-3 h-4 w-72 max-w-full" />
      <div className="mt-6 space-y-3">
        {Array.from({ length: rows }, (_, index) => (
          <Skeleton key={index} className="h-14" />
        ))}
      </div>
    </Card>
  );
}
