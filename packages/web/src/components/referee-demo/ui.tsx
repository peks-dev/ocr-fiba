"use client";

import { useState } from "react";
import { CircleCheck, TriangleAlert } from "lucide-react";

import { Badge, type BadgeTone } from "@/components/ui/badge";
import { Field, Input } from "@/components/ui/input";
import { cn } from "@/lib/cn";

import type { IssueSeverity } from "./types";

const SEVERITY: Record<IssueSeverity, { label: string; tone: BadgeTone }> = {
  critical: { label: "Crítico", tone: "danger" },
  high: { label: "Por cuadrar", tone: "danger" },
  medium: { label: "Revisar", tone: "warning" },
  low: { label: "Menor", tone: "neutral" },
};

export function SeverityBadge({ severity }: { severity: IssueSeverity }) {
  // Engine warnings may carry a severity this list does not know yet.
  const { label, tone } = SEVERITY[severity] ?? SEVERITY.low;
  return <Badge tone={tone}>{label}</Badge>;
}

export function StatusLine({ status, blockingCount, className }: { status: "cuadrada" | "con_observaciones"; blockingCount: number; className?: string }) {
  const settled = status === "cuadrada";
  const Icon = settled ? CircleCheck : TriangleAlert;
  return (
    <p role="status" className={cn("flex items-center gap-2 text-sm font-semibold", settled ? "text-success" : "text-warning", className)}>
      <Icon className="size-4.5 shrink-0" aria-hidden="true" />
      {settled ? "Acta cuadrada, lista para enviar" : `${blockingCount} ${blockingCount === 1 ? "dato" : "datos"} por cuadrar`}
    </p>
  );
}

// Final score, laid out the way it is read aloud: home, score, away.
export function Scoreboard({ teamA, teamB, scoreA, scoreB }: { teamA: string; teamB: string; scoreA: number | null; scoreB: number | null }) {
  return (
    <div className="grid grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)] items-center gap-3 sm:gap-5">
      <h2 className="sr-only">
        {teamA} contra {teamB}
      </h2>
      <p className="line-clamp-2 text-right text-base leading-5 font-semibold text-ink sm:text-xl sm:leading-6">{teamA}</p>
      <p className="font-score flex items-center gap-2 text-4xl leading-none text-ink sm:gap-3 sm:text-5xl">
        {scoreA ?? "–"}
        <span className="text-2xl text-faint" aria-hidden="true">
          :
        </span>
        {scoreB ?? "–"}
      </p>
      <p className="line-clamp-2 text-base leading-5 font-semibold text-ink sm:text-xl sm:leading-6">{teamB}</p>
    </div>
  );
}

type FieldProps = { label: string; className?: string; labelClassName?: string; highlighted?: boolean };

// A text input on purpose: type="number" changes its value when the page is
// scrolled with the pointer over it, which silently corrupts a score.
export function NumberField({ label, value, onChange, className, labelClassName, highlighted = false }: FieldProps & { value: number | null; onChange: (value: number | null) => void }) {
  return (
    <Field label={label} className={className} labelClassName={labelClassName}>
      <Input
        inputMode="numeric"
        autoComplete="off"
        maxLength={3}
        value={value ?? ""}
        aria-invalid={highlighted || undefined}
        onFocus={(event) => event.target.select()}
        onChange={(event) => {
          const digits = event.target.value.replace(/\D/g, "");
          onChange(digits === "" ? null : Number(digits));
        }}
        className="px-2 text-center tabular-nums sm:px-2"
      />
    </Field>
  );
}

export function TextField({
  label,
  value,
  onChange,
  placeholder,
  className,
  labelClassName,
  inputClassName,
  inputMode,
  highlighted = false,
}: FieldProps & {
  value: string;
  onChange: (value: string) => void;
  placeholder?: string;
  inputClassName?: string;
  inputMode?: "numeric" | "text";
}) {
  // Callers normalize the value (trim, split into fouls). Holding the raw text
  // while the field has focus keeps spaces and deletions from jumping back.
  const [draft, setDraft] = useState<string | null>(null);
  return (
    <Field label={label} className={className} labelClassName={labelClassName}>
      <Input
        value={draft ?? value}
        autoComplete="off"
        inputMode={inputMode}
        placeholder={placeholder}
        aria-invalid={highlighted || undefined}
        onChange={(event) => {
          setDraft(event.target.value);
          onChange(event.target.value);
        }}
        onBlur={() => setDraft(null)}
        className={inputClassName}
      />
    </Field>
  );
}
