import { cn } from "@/lib/cn";

// A row of figures split by hairlines, like the boxes on a scoresheet.
export function StatRow({ className, children }: { className?: string; children: React.ReactNode }) {
  return (
    <dl className={cn("grid grid-cols-2 gap-px overflow-hidden rounded-card border border-border bg-border sm:grid-cols-4", className)}>
      {children}
    </dl>
  );
}

export function Stat({ label, value, hint, className }: { label: string; value: React.ReactNode; hint?: string; className?: string }) {
  return (
    <div className={cn("flex min-w-0 flex-col bg-surface px-4 py-3.5", className)}>
      <dt className="text-sm text-muted">{label}</dt>
      <dd className="font-score mt-1 text-3xl leading-none text-ink">{value}</dd>
      {hint ? <dd className="mt-1.5 text-xs text-muted">{hint}</dd> : null}
    </div>
  );
}

export function Jersey({ number, active = false, className }: { number: React.ReactNode; active?: boolean; className?: string }) {
  return (
    <span
      className={cn(
        "font-score grid h-9 min-w-9 shrink-0 place-items-center rounded-field border px-1 text-lg leading-none",
        active ? "border-primary bg-primary text-primary-contrast" : "border-border bg-surface text-ink",
        className,
      )}
    >
      {number}
    </span>
  );
}

export function ResultBadge({ label }: { label: string }) {
  const tone = label === "Win" ? "bg-success-soft text-success" : label === "Loss" ? "bg-danger-soft text-danger" : "bg-elevated text-muted";
  return <span className={cn("shrink-0 rounded-field px-2 py-0.5 text-xs font-semibold whitespace-nowrap", tone)}>{label}</span>;
}
