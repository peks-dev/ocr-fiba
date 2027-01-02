"use client";

import { ToggleGroup } from "radix-ui";

import { cn } from "@/lib/cn";

// Single-choice control for two to four short options.
export function Segmented<T extends string>({
  value,
  onValueChange,
  options,
  className,
  invalid = false,
  "aria-label": ariaLabel,
}: {
  value: T;
  onValueChange: (value: T) => void;
  options: { value: T; label: React.ReactNode }[];
  className?: string;
  invalid?: boolean;
  "aria-label": string;
}) {
  return (
    <ToggleGroup.Root
      type="single"
      value={value}
      // Radix emits "" when the active item is pressed again; keep the choice.
      onValueChange={(next) => next && onValueChange(next as T)}
      aria-label={ariaLabel}
      className={cn("flex min-w-0 gap-1 rounded-card border border-border bg-elevated p-1", invalid && "border-warning bg-warning-soft", className)}
    >
      {options.map((option) => (
        <ToggleGroup.Item
          key={option.value}
          value={option.value}
          className="h-9 min-w-0 flex-auto truncate rounded-field px-3 text-sm font-medium whitespace-nowrap text-muted transition-colors hover:text-ink data-[state=on]:bg-surface data-[state=on]:font-semibold data-[state=on]:text-ink data-[state=on]:shadow-sm data-[state=on]:ring-1 data-[state=on]:ring-border"
        >
          {option.label}
        </ToggleGroup.Item>
      ))}
    </ToggleGroup.Root>
  );
}
