import { cn } from "@/lib/cn";
import type { QuarterKey } from "@/lib/quarter-breakdown";

// Same color convention as the scorer's pens: Q1 and Q3 red, the rest blue.
export function isOddQuarter(key: QuarterKey) {
  return key === "first" || key === "third";
}

export function QuarterLabel({ quarter, children, className }: { quarter: QuarterKey; children: React.ReactNode; className?: string }) {
  return <span className={cn("font-score", isOddQuarter(quarter) ? "text-pen-odd" : "text-pen-even", className)}>{children}</span>;
}

// Columns with a shared baseline, one per quarter, value on top.
export function QuarterPoints({ items, label }: { items: { key: QuarterKey; label: string; value: number; note?: string }[]; label: string }) {
  const max = Math.max(...items.map((item) => item.value), 1);
  return (
    <div role="group" aria-label={label} className="flex gap-3 sm:gap-5">
      {items.map((item) => (
        <div key={item.key} className="min-w-0 flex-1">
          <div className="flex h-24 flex-col justify-end border-b border-faint">
            <span className="font-score text-center text-lg leading-none text-ink">{item.value}</span>
            <div
              className={cn("mx-auto mt-1 w-full max-w-12 rounded-t-[4px]", isOddQuarter(item.key) ? "bg-pen-odd" : "bg-pen-even")}
              style={{ height: `${(item.value / max) * 66}%` }}
            />
          </div>
          <p className="mt-1.5 text-center text-sm">
            <QuarterLabel quarter={item.key}>{item.label}</QuarterLabel>
          </p>
          {item.note !== undefined ? <p className="truncate text-center text-xs text-muted">{item.note || "–"}</p> : null}
        </div>
      ))}
    </div>
  );
}
